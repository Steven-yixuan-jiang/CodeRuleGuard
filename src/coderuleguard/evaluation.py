from __future__ import annotations

import subprocess
import hashlib
from collections import defaultdict
from pathlib import Path

from .bad_patterns import bad_pattern_context_matches, bad_pattern_matches
from .miner import transaction_matches
from .ast_features import analyze_source, name_tokens
from .models import BadPattern, FeatureTransaction, Finding, HistoryEvent, Rule
from .mutation import mutate_source
from .reviewer import review_source


def _metric(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return round(precision, 6), round(recall, 6), round(f1, 6)


def _mutated_target_is_detected(
    original_source: str,
    mutated_source: str,
    transaction: FeatureTransaction,
    rule: Rule,
    findings: list[Finding],
) -> bool:
    original_matches = sorted(
        (
            item
            for item in analyze_source(
                transaction.repository_id,
                transaction.path,
                original_source,
            )
            if item.kind == transaction.kind and item.name == transaction.name
        ),
        key=lambda item: item.lineno,
    )
    occurrence = next(
        (
            index
            for index, item in enumerate(original_matches)
            if item.lineno == transaction.lineno
        ),
        None,
    )
    if occurrence is None:
        return False
    mutated_matches = sorted(
        (
            item
            for item in analyze_source(
                transaction.repository_id,
                transaction.path,
                mutated_source,
            )
            if item.kind == transaction.kind and item.name == transaction.name
        ),
        key=lambda item: item.lineno,
    )
    if occurrence >= len(mutated_matches):
        return False
    target_line = mutated_matches[occurrence].lineno
    return any(
        item.rule_id == rule.rule_id
        and item.entity_kind == transaction.kind
        and item.entity_name == transaction.name
        and item.line == target_line
        for item in findings
    )


def evaluate_synthetic_mutations(
    rules: list[Rule],
    test_transactions: dict[str, list[FeatureTransaction]],
    source_roots: dict[str, Path],
    max_mutations_per_rule: int = 20,
) -> dict[str, object]:
    source_cache: dict[tuple[str, str], str] = {}
    original_review_cache: dict[tuple[str, str], set[tuple[str, int]]] = {}
    rule_rows: list[dict[str, object]] = []
    examples: list[dict[str, object]] = []
    example_counts: dict[str, int] = defaultdict(int)
    total_tp = total_fp = total_fn = total_tn = 0
    total_original_fp = total_original_tn = 0
    mutation_failures = 0
    for rule in rules:
        applicable = [
            transaction
            for transaction in test_transactions.get(rule.repository_id, [])
            if transaction_matches(rule, transaction)
        ]
        tp = fp = fn = tn = 0
        all_original_fp = 0
        all_original_tn = 0
        compliant: list[FeatureTransaction] = []
        original_predictions: list[tuple[FeatureTransaction, bool]] = []
        for transaction in applicable:
            key = (rule.repository_id, transaction.path)
            if key not in source_cache:
                path = source_roots[rule.repository_id] / transaction.path
                source_cache[key] = path.read_text(encoding="utf-8", errors="ignore")
            if key not in original_review_cache:
                findings = review_source(
                    rule.repository_id,
                    transaction.path,
                    source_cache[key],
                    rules,
                )
                original_review_cache[key] = {(item.rule_id, item.line) for item in findings}
            predicted = (rule.rule_id, transaction.lineno) in original_review_cache[key]
            original_predictions.append((transaction, predicted))
            if predicted:
                all_original_fp += 1
            else:
                all_original_tn += 1
            if rule.consequent in transaction.features:
                compliant.append(transaction)

        mutation_transactions = sorted(
            compliant,
            key=lambda item: hashlib.sha256(
                f"{item.path}:{item.lineno}:{item.name}".encode("utf-8")
            ).digest(),
        )[:max_mutations_per_rule]
        for transaction in mutation_transactions:
            key = (rule.repository_id, transaction.path)
            mutated = mutate_source(source_cache[key], transaction, rule)
            if mutated is None:
                mutation_failures += 1
                continue
            findings = review_source(rule.repository_id, transaction.path, mutated, rules)
            predicted = _mutated_target_is_detected(
                source_cache[key],
                mutated,
                transaction,
                rule,
                findings,
            )
            if predicted:
                tp += 1
            else:
                fn += 1
            if (
                predicted
                and len(mutated) <= 20000
                and example_counts[rule.repository_id] < 5
            ):
                examples.append(
                    {
                        "rule_id": rule.rule_id,
                        "repository_id": rule.repository_id,
                        "path": transaction.path,
                        "entity": transaction.name,
                        "mutation": f"remove {rule.consequent}",
                        "detected": predicted,
                        "source": mutated,
                    }
                )
                example_counts[rule.repository_id] += 1
        negative_count = tp + fn
        negative_sample = sorted(
            original_predictions,
            key=lambda item: hashlib.sha256(
                f"{item[0].path}:{item[0].lineno}:{item[0].name}:negative".encode("utf-8")
            ).digest(),
        )[:negative_count]
        for _, predicted in negative_sample:
            if predicted:
                fp += 1
            else:
                tn += 1
        precision, recall, f1 = _metric(tp, fp, fn)
        rule_rows.append(
            {
                "rule_id": rule.rule_id,
                "repository_id": rule.repository_id,
                "applicable_originals": len(applicable),
                "test_support_count": len(compliant),
                "test_confidence": (
                    round(len(compliant) / len(applicable), 6)
                    if applicable
                    else None
                ),
                "mutations": tp + fn,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "tn": tn,
                "all_original_fp": all_original_fp,
                "all_original_tn": all_original_tn,
                "original_false_positive_rate": round(
                    all_original_fp / (all_original_fp + all_original_tn), 6
                )
                if all_original_fp + all_original_tn
                else 0.0,
                "precision": precision,
                "recall": recall,
                "f1": f1,
            }
        )
        total_tp += tp
        total_fp += fp
        total_fn += fn
        total_tn += tn
        total_original_fp += all_original_fp
        total_original_tn += all_original_tn
    precision, recall, f1 = _metric(total_tp, total_fp, total_fn)
    evaluated_rule_count = sum(row["mutations"] > 0 for row in rule_rows)
    repository_rows: list[dict[str, object]] = []
    for repository_id in sorted({rule.repository_id for rule in rules}):
        rows = [row for row in rule_rows if row["repository_id"] == repository_id]
        tp = sum(int(row["tp"]) for row in rows)
        fp = sum(int(row["fp"]) for row in rows)
        fn = sum(int(row["fn"]) for row in rows)
        tn = sum(int(row["tn"]) for row in rows)
        original_fp = sum(int(row["all_original_fp"]) for row in rows)
        original_tn = sum(int(row["all_original_tn"]) for row in rows)
        repository_precision, repository_recall, repository_f1 = _metric(tp, fp, fn)
        repository_rows.append(
            {
                "repository_id": repository_id,
                "rule_count": len(rows),
                "evaluated_rule_count": sum(int(row["mutations"]) > 0 for row in rows),
                "mutations": tp + fn,
                "precision": repository_precision,
                "recall": repository_recall,
                "f1": repository_f1,
                "test_applicable_pairs": original_fp + original_tn,
                "test_alert_count": original_fp,
                "test_alert_rate": (
                    round(original_fp / (original_fp + original_tn), 6)
                    if original_fp + original_tn
                    else None
                ),
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "tn": tn,
            }
        )
    return {
        "summary": {
            "rule_count": len(rules),
            "evaluated_rule_count": evaluated_rule_count,
            "rules_without_mutations": len(rules) - evaluated_rule_count,
            "test_applicable_pairs": total_original_fp + total_original_tn,
            "test_support_pairs": total_original_tn,
            "true_positives": total_tp,
            "false_positives": total_fp,
            "false_negatives": total_fn,
            "true_negatives": total_tn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "mutation_failures": mutation_failures,
            "balanced_negative_sampling": True,
            "all_original_false_positives": total_original_fp,
            "all_original_true_negatives": total_original_tn,
            "original_false_positive_rate": round(
                total_original_fp / (total_original_fp + total_original_tn), 6
            )
            if total_original_fp + total_original_tn
            else 0.0,
        },
        "by_repository": repository_rows,
        "per_rule": rule_rows,
        "examples": examples,
    }


def _git_show(repository: Path, revision: str, path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{revision}:{path}"],
        cwd=repository,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    return result.stdout if result.returncode == 0 else None


def _event_is_detected(
    source: str,
    event: HistoryEvent,
    rule: Rule,
    findings: list[Finding],
) -> bool:
    matching_transactions = sorted(
        (
            transaction
            for transaction in analyze_source(event.repository_id, event.path, source)
            if transaction.kind == event.kind and transaction.name == event.name
        ),
        key=lambda transaction: transaction.lineno,
    )
    if event.entity_occurrence >= len(matching_transactions):
        return False
    target_line = matching_transactions[event.entity_occurrence].lineno
    return any(
        item.rule_id == rule.rule_id
        and item.entity_kind == event.kind
        and item.entity_name == event.name
        and item.line == target_line
        for item in findings
    )


def evaluate_history_corrections(
    rules: list[Rule],
    events: list[HistoryEvent],
    history_roots: dict[str, Path],
    limit: int = 60,
) -> dict[str, object]:
    rules_by_signature: dict[tuple[str, str, str, str], list[Rule]] = defaultdict(list)
    for rule in rules:
        rules_by_signature[(rule.repository_id, rule.scope, rule.entity_kind, rule.consequent)].append(rule)
    cases: list[dict[str, object]] = []
    cases_per_commit_rule: dict[tuple[str, str], int] = defaultdict(int)
    inspected_pairs = 0
    inapplicable_before = 0
    for event in events:
        if (
            event.split != "test"
            or event.direction != "added"
            or not event.entity_existed
        ):
            continue
        matching_rules = rules_by_signature.get(
            (event.repository_id, event.scope, event.kind, event.feature),
            [],
        )
        matching_rules = [
            rule
            for rule in matching_rules
            if not rule.name_token or rule.name_token in name_tokens(event.name)
        ]
        if not matching_rules or event.repository_id not in history_roots:
            continue
        before = _git_show(history_roots[event.repository_id], event.parent, event.path)
        after = _git_show(history_roots[event.repository_id], event.commit, event.path)
        if before is None or after is None:
            continue
        for rule in matching_rules:
            case_key = (event.commit, rule.rule_id)
            if cases_per_commit_rule[case_key] >= 5:
                continue
            try:
                before_findings = review_source(event.repository_id, event.path, before, rules)
                after_findings = review_source(event.repository_id, event.path, after, rules)
            except (SyntaxError, UnicodeError, ValueError):
                continue
            before_detected = _event_is_detected(
                before,
                event,
                rule,
                before_findings,
            )
            after_clear = not _event_is_detected(
                after,
                event,
                rule,
                after_findings,
            )
            inspected_pairs += 1
            if not before_detected:
                inapplicable_before += 1
                continue
            cases.append(
                {
                    "rule_id": rule.rule_id,
                    "repository_id": event.repository_id,
                    "commit": event.commit,
                    "parent": event.parent,
                    "path": event.path,
                    "entity": event.name,
                    "entity_occurrence": event.entity_occurrence,
                    "feature_added": event.feature,
                    "before_detected": before_detected,
                    "after_clear": after_clear,
                    "pair_success": before_detected and after_clear,
                }
            )
            cases_per_commit_rule[case_key] += 1
            if len(cases) >= limit:
                break
        if len(cases) >= limit:
            break
    successes = sum(bool(case["pair_success"]) for case in cases)
    return {
        "summary": {
            "inspected_event_rule_pairs": inspected_pairs,
            "inapplicable_before_change": inapplicable_before,
            "case_count": len(cases),
            "successful_pairs": successes,
            "pair_accuracy": round(successes / len(cases), 6) if cases else None,
        },
        "cases": cases,
    }


def evaluate_bad_patterns(
    patterns: list[BadPattern],
    test_transactions: dict[str, list[FeatureTransaction]],
    history_events: list[HistoryEvent],
    history_evaluation: dict[str, object],
) -> dict[str, object]:
    """Evaluate bad-pattern recurrence on data excluded from pattern mining.

    Snapshot recurrence is descriptive rather than a labelled accuracy metric.  The
    two pattern families have different history evidence: missing-expected patterns
    reuse source-rule correction cases, while historically-removed patterns are
    checked against held-out history directions.
    """

    history_cases = history_evaluation.get("cases", [])
    if not isinstance(history_cases, list):
        history_cases = []
    cases_by_rule: dict[str, list[dict[str, object]]] = defaultdict(list)
    for case in history_cases:
        if not isinstance(case, dict):
            continue
        rule_id = case.get("rule_id")
        if isinstance(rule_id, str):
            cases_by_rule[rule_id].append(case)

    test_events_by_signature: dict[
        tuple[str, str, str, str], list[HistoryEvent]
    ] = defaultdict(list)
    for event in history_events:
        if event.split == "test" and event.entity_existed:
            test_events_by_signature[
                (event.repository_id, event.scope, event.kind, event.feature)
            ].append(event)

    per_pattern: list[dict[str, object]] = []
    total_contexts = 0
    total_recurrences = 0
    history_removed = 0
    history_added = 0
    missing_history_cases = 0
    missing_successful_cases = 0
    for pattern in patterns:
        repository_transactions = test_transactions.get(pattern.repository_id, [])
        contexts = [
            transaction
            for transaction in repository_transactions
            if bad_pattern_context_matches(pattern, transaction)
        ]
        recurrences = [
            transaction
            for transaction in contexts
            if bad_pattern_matches(pattern, transaction)
        ]
        row: dict[str, object] = {
            "pattern_id": pattern.pattern_id,
            "pattern_type": pattern.pattern_type,
            "repository_id": pattern.repository_id,
            "test_context_count": len(contexts),
            "test_recurrence_count": len(recurrences),
            "test_recurrence_rate": (
                round(len(recurrences) / len(contexts), 6) if contexts else None
            ),
            "history_test_corrections": 0,
            "history_test_introductions": 0,
            "history_test_direction_consistency": None,
            "source_rule_history_case_count": 0,
            "source_rule_successful_case_count": 0,
        }
        if pattern.pattern_type == "missing_expected" and pattern.source_rule_id:
            cases = cases_by_rule.get(pattern.source_rule_id, [])
            successful = sum(bool(case.get("pair_success")) for case in cases)
            row["source_rule_history_case_count"] = len(cases)
            row["source_rule_successful_case_count"] = successful
            missing_history_cases += len(cases)
            missing_successful_cases += successful
        elif pattern.pattern_type == "historically_removed":
            matching_events = test_events_by_signature.get(
                (
                    pattern.repository_id,
                    pattern.scope,
                    pattern.entity_kind,
                    pattern.feature,
                ),
                [],
            )
            removed = sum(event.direction == "removed" for event in matching_events)
            added = sum(event.direction == "added" for event in matching_events)
            directional_total = removed + added
            row["history_test_corrections"] = removed
            row["history_test_introductions"] = added
            row["history_test_direction_consistency"] = (
                round(removed / directional_total, 6) if directional_total else None
            )
            history_removed += removed
            history_added += added
        per_pattern.append(row)
        total_contexts += len(contexts)
        total_recurrences += len(recurrences)

    by_type: list[dict[str, object]] = []
    for pattern_type in sorted({pattern.pattern_type for pattern in patterns}):
        rows = [row for row in per_pattern if row["pattern_type"] == pattern_type]
        contexts = sum(int(row["test_context_count"]) for row in rows)
        recurrences = sum(int(row["test_recurrence_count"]) for row in rows)
        by_type.append(
            {
                "pattern_type": pattern_type,
                "pattern_count": len(rows),
                "patterns_with_test_context": sum(
                    int(row["test_context_count"]) > 0 for row in rows
                ),
                "patterns_with_test_recurrence": sum(
                    int(row["test_recurrence_count"]) > 0 for row in rows
                ),
                "test_context_count": contexts,
                "test_recurrence_count": recurrences,
                "test_recurrence_rate": (
                    round(recurrences / contexts, 6) if contexts else None
                ),
            }
        )

    history_direction_total = history_removed + history_added
    return {
        "summary": {
            "pattern_count": len(patterns),
            "patterns_with_test_context": sum(
                int(row["test_context_count"]) > 0 for row in per_pattern
            ),
            "patterns_with_test_recurrence": sum(
                int(row["test_recurrence_count"]) > 0 for row in per_pattern
            ),
            "test_context_count": total_contexts,
            "test_recurrence_count": total_recurrences,
            "test_recurrence_rate": (
                round(total_recurrences / total_contexts, 6)
                if total_contexts
                else None
            ),
            "missing_expected_history_case_count": missing_history_cases,
            "missing_expected_successful_history_cases": missing_successful_cases,
            "historically_removed_test_corrections": history_removed,
            "historically_removed_test_introductions": history_added,
            "historically_removed_test_direction_consistency": (
                round(history_removed / history_direction_total, 6)
                if history_direction_total
                else None
            ),
        },
        "by_type": by_type,
        "per_pattern": per_pattern,
    }
