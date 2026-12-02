from __future__ import annotations

import json
from pathlib import Path

from .ast_features import analyze_source, feature_value
from .bad_patterns import bad_pattern_matches
from .miner import transaction_matches
from .models import BadPattern, BadPatternFinding, Finding, Rule


def load_rules(path: Path) -> list[Rule]:
    values = json.loads(path.read_text(encoding="utf-8"))
    return [Rule.from_dict(value) for value in values]


def review_source(
    repository_id: str,
    path: str,
    source: str,
    rules: list[Rule],
) -> list[Finding]:
    path = path.replace("\\", "/")
    transactions = analyze_source(repository_id, path, source)
    findings: list[Finding] = []
    for rule in rules:
        if rule.repository_id != repository_id:
            continue
        for transaction in transactions:
            if not transaction_matches(rule, transaction):
                continue
            if rule.consequent in transaction.features:
                continue
            severity = (
                "high"
                if rule.confidence >= 0.9 and rule.validation_confidence == 1.0
                else "medium"
            )
            message = (
                f"{transaction.kind} `{transaction.name}` does not satisfy "
                f"the project rule for `{feature_value(rule.consequent)}`."
            )
            findings.append(
                Finding(
                    rule_id=rule.rule_id,
                    severity=severity,
                    path=path,
                    line=transaction.lineno,
                    entity_kind=transaction.kind,
                    entity_name=transaction.name,
                    message=message,
                    rule=rule.rule_en,
                    confidence=rule.confidence,
                    evidence=rule.evidence,
                )
            )
    findings.sort(key=lambda item: (item.line, item.rule_id, item.entity_name))
    return findings


def review_bad_patterns(
    repository_id: str,
    path: str,
    source: str,
    patterns: list[BadPattern],
) -> list[BadPatternFinding]:
    path = path.replace("\\", "/")
    transactions = analyze_source(repository_id, path, source)
    findings: list[BadPatternFinding] = []
    for pattern in patterns:
        if pattern.repository_id != repository_id:
            continue
        for transaction in transactions:
            if not bad_pattern_matches(pattern, transaction):
                continue
            line = (
                transaction.feature_lines.get(pattern.feature, transaction.lineno)
                if pattern.suggested_action == "remove_present"
                else transaction.lineno
            )
            action = (
                "restore the expected structure"
                if pattern.suggested_action == "restore_missing"
                else "review and remove the historically deleted structure"
            )
            findings.append(
                BadPatternFinding(
                    pattern_id=pattern.pattern_id,
                    pattern_type=pattern.pattern_type,
                    suggested_action=pattern.suggested_action,
                    severity=pattern.severity,
                    path=path,
                    line=line,
                    entity_line=transaction.lineno,
                    entity_kind=transaction.kind,
                    entity_name=transaction.name,
                    message=(
                        f"{transaction.kind} `{transaction.name}` matches "
                        f"`{pattern.pattern_type}`; {action} for "
                        f"`{feature_value(pattern.feature)}`."
                    ),
                    pattern=pattern.pattern_en,
                    feature=pattern.feature,
                    score=pattern.score,
                    source_rule_id=pattern.source_rule_id,
                    evidence=pattern.evidence,
                    history_evidence=pattern.history_evidence,
                )
            )
    findings.sort(
        key=lambda item: (item.line, item.pattern_id, item.entity_name)
    )
    return findings


def review_diff(
    repository_id: str,
    path: str,
    before_source: str,
    after_source: str,
    rules: list[Rule],
) -> list[Finding]:
    before = review_source(repository_id, path, before_source, rules)
    after = review_source(repository_id, path, after_source, rules)
    before_signatures = _finding_signatures(
        repository_id,
        path,
        before_source,
        before,
    )
    after_signatures = _finding_signatures(
        repository_id,
        path,
        after_source,
        after,
    )
    return [
        finding
        for finding, signature in zip(after, after_signatures)
        if signature not in before_signatures
    ]


def _finding_signatures(
    repository_id: str,
    path: str,
    source: str,
    findings: list[Finding],
) -> list[tuple[str, str, str, int]]:
    occurrences: dict[tuple[str, str, int], int] = {}
    counts: dict[tuple[str, str], int] = {}
    for transaction in sorted(
        analyze_source(repository_id, path, source),
        key=lambda item: item.lineno,
    ):
        key = (transaction.kind, transaction.name)
        occurrence = counts.get(key, 0)
        occurrences[(transaction.kind, transaction.name, transaction.lineno)] = occurrence
        counts[key] = occurrence + 1
    return [
        (
            finding.rule_id,
            finding.entity_kind,
            finding.entity_name,
            occurrences.get(
                (finding.entity_kind, finding.entity_name, finding.line),
                0,
            ),
        )
        for finding in findings
    ]


def review_file(
    repository_id: str,
    file_path: Path,
    repository_root: Path,
    rules: list[Rule],
) -> list[Finding]:
    relative = str(file_path.relative_to(repository_root)).replace("\\", "/")
    source = file_path.read_text(encoding="utf-8", errors="ignore")
    return review_source(repository_id, relative, source, rules)
