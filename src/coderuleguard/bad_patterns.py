from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .ast_features import feature_category, feature_is_eligible, feature_value, name_tokens
from .miner import transaction_matches, wilson_lower_bound
from .models import BadPattern, FeatureTransaction, HistoryEvent, RepositorySpec, Rule


def load_bad_patterns(path: Path) -> list[BadPattern]:
    values = json.loads(path.read_text(encoding="utf-8"))
    return [BadPattern.from_dict(value) for value in values]


def bad_pattern_context_matches(
    pattern: BadPattern,
    transaction: FeatureTransaction,
) -> bool:
    if transaction.repository_id != pattern.repository_id:
        return False
    if transaction.scope != pattern.scope or transaction.kind != pattern.entity_kind:
        return False
    if pattern.name_token and pattern.name_token not in name_tokens(transaction.name):
        return False
    return set(pattern.requires).issubset(transaction.features)


def bad_pattern_matches(
    pattern: BadPattern,
    transaction: FeatureTransaction,
) -> bool:
    if not bad_pattern_context_matches(pattern, transaction):
        return False
    if pattern.suggested_action == "restore_missing":
        return pattern.feature not in transaction.features
    if pattern.suggested_action == "remove_present":
        return pattern.feature in transaction.features
    raise ValueError(f"unsupported bad-pattern action: {pattern.suggested_action}")


def _feature_phrase_en(feature: str) -> str:
    category = feature_category(feature)
    value = feature_value(feature)
    if category == "annotation":
        return "type annotations"
    if category == "async":
        return "an `async def` declaration"
    if category == "base":
        return f"the `{value}` base class"
    if category == "decorator":
        return f"the `{value}` decorator"
    if category == "import":
        return f"the `{value}` import"
    if category == "call":
        return f"the `{value}` call"
    if category == "export":
        return "an explicit `__all__` export list"
    return f"the `{feature}` feature"


def _feature_phrase_zh(feature: str) -> str:
    category = feature_category(feature)
    value = feature_value(feature)
    if category == "annotation":
        return "类型标注"
    if category == "async":
        return "`async def` 声明"
    if category == "base":
        return f"`{value}` 基类"
    if category == "decorator":
        return f"`{value}` 装饰器"
    if category == "import":
        return f"`{value}` 导入"
    if category == "call":
        return f"`{value}` 调用"
    if category == "export":
        return "显式 `__all__` 导出列表"
    return f"`{feature}` 特征"


def _snapshot_evidence(
    transactions: Iterable[FeatureTransaction],
    feature: str,
    feature_is_present: bool,
    limit: int = 5,
) -> list[dict[str, object]]:
    evidence: list[dict[str, object]] = []
    for transaction in sorted(
        transactions,
        key=lambda item: (item.path, item.lineno, item.kind, item.name),
    ):
        if (feature in transaction.features) != feature_is_present:
            continue
        evidence.append(
            {
                "file": transaction.path,
                "line": (
                    transaction.feature_lines.get(feature, transaction.lineno)
                    if feature_is_present
                    else transaction.lineno
                ),
                "entity_kind": transaction.kind,
                "entity_name": transaction.name,
                "source": "snapshot",
            }
        )
        if len(evidence) >= limit:
            break
    return evidence


def _history_evidence(
    events: Iterable[HistoryEvent],
    correction_direction: str,
    limit: int = 5,
) -> list[dict[str, object]]:
    ordered = sorted(
        events,
        key=lambda event: (
            event.direction != correction_direction,
            event.commit,
            event.path,
            event.line,
        ),
    )
    return [event.to_dict() for event in ordered[:limit]]


def _rate(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 6) if denominator else None


def _missing_expected_patterns(
    rules: list[Rule],
    train_by_repository: dict[str, list[FeatureTransaction]],
    validation_by_repository: dict[str, list[FeatureTransaction]],
    minimum_occurrences: int,
) -> list[BadPattern]:
    patterns: list[BadPattern] = []
    for rule in rules:
        train_context = [
            transaction
            for transaction in train_by_repository.get(rule.repository_id, [])
            if transaction_matches(rule, transaction)
        ]
        validation_context = [
            transaction
            for transaction in validation_by_repository.get(rule.repository_id, [])
            if transaction_matches(rule, transaction)
        ]
        train_bad = [
            transaction
            for transaction in train_context
            if rule.consequent not in transaction.features
        ]
        validation_bad = [
            transaction
            for transaction in validation_context
            if rule.consequent not in transaction.features
        ]
        bad_count = len(train_bad) + len(validation_bad)
        if bad_count < minimum_occurrences:
            continue
        history_total = rule.history_additions + rule.history_removals
        history_confidence = (
            (rule.history_additions + 1) / (history_total + 2)
            if history_total
            else None
        )
        stability = rule.generalization_stability or 0.0
        specificity = min(rule.project_specificity or 0.0, 3.0)
        score = rule.validation_wilson_lower_bound * max(stability, 0.5)
        score *= math.log2(bad_count + 1)
        score *= 1.0 + 0.05 * specificity
        if history_confidence is not None:
            score *= 0.9 + 0.2 * history_confidence
        phrase_en = _feature_phrase_en(rule.consequent)
        phrase_zh = _feature_phrase_zh(rule.consequent)
        patterns.append(
            BadPattern(
                pattern_id="",
                pattern_type="missing_expected",
                repository_id=rule.repository_id,
                repository=rule.repository,
                commit=rule.commit,
                scope=rule.scope,
                entity_kind=rule.entity_kind,
                name_token=rule.name_token,
                requires=list(rule.requires),
                feature=rule.consequent,
                category=rule.category,
                source_rule_id=rule.rule_id,
                suggested_action="restore_missing",
                train_bad_count=len(train_bad),
                train_context_count=len(train_context),
                train_bad_rate=round(len(train_bad) / len(train_context), 6),
                validation_bad_count=len(validation_bad),
                validation_context_count=len(validation_context),
                validation_bad_rate=_rate(len(validation_bad), len(validation_context)),
                quality_lower_bound=rule.validation_wilson_lower_bound,
                history_corrections=rule.history_additions,
                history_introductions=rule.history_removals,
                history_commits=rule.history_commits,
                history_correction_confidence=(
                    round(history_confidence, 6)
                    if history_confidence is not None
                    else None
                ),
                history_wilson_lower_bound=round(
                    wilson_lower_bound(rule.history_additions, history_total),
                    6,
                ),
                score=round(score, 6),
                severity=(
                    "high"
                    if rule.validation_wilson_lower_bound >= 0.7 and bad_count >= 3
                    else "medium"
                ),
                pattern_en=(
                    f"Entities covered by `{rule.rule_id}` repeatedly omit {phrase_en}; "
                    "treat the omission as an anomalous coding pattern."
                ),
                pattern_zh=(
                    f"受 `{rule.rule_id}` 约束的实体反复缺少{phrase_zh}，"
                    "应将该缺失视为异常编程模式。"
                ),
                evidence=_snapshot_evidence(
                    train_bad + validation_bad,
                    rule.consequent,
                    feature_is_present=False,
                ),
                history_evidence=list(rule.history_evidence),
            )
        )
    return patterns


def _historically_removed_patterns(
    specs: list[RepositorySpec],
    rules: list[Rule],
    train_by_repository: dict[str, list[FeatureTransaction]],
    validation_by_repository: dict[str, list[FeatureTransaction]],
    events: list[HistoryEvent],
    minimum_corrections: int,
    minimum_correction_confidence: float,
    minimum_wilson_lower_bound: float,
) -> tuple[list[BadPattern], dict[str, int]]:
    grouped: dict[tuple[str, str, str, str], list[HistoryEvent]] = defaultdict(list)
    for event in events:
        if (
            event.split == "train"
            and event.entity_existed
            and feature_is_eligible(event.feature)
        ):
            grouped[
                (event.repository_id, event.scope, event.kind, event.feature)
            ].append(event)
    spec_by_id = {spec.id: spec for spec in specs}
    good_signatures = {
        (rule.repository_id, rule.scope, rule.entity_kind, rule.consequent)
        for rule in rules
    }
    patterns: list[BadPattern] = []
    rejected_conflicts = 0
    rejected_quality = 0
    for signature, matching_events in grouped.items():
        repository_id, scope, kind, feature = signature
        counts = Counter(event.direction for event in matching_events)
        corrections = counts["removed"]
        introductions = counts["added"]
        total = corrections + introductions
        confidence = corrections / total if total else 0.0
        lower_bound = wilson_lower_bound(corrections, total)
        if (
            corrections < minimum_corrections
            or confidence < minimum_correction_confidence
            or lower_bound < minimum_wilson_lower_bound
        ):
            rejected_quality += 1
            continue
        if signature in good_signatures:
            rejected_conflicts += 1
            continue
        spec = spec_by_id.get(repository_id)
        if spec is None:
            continue
        train_context = [
            transaction
            for transaction in train_by_repository.get(repository_id, [])
            if transaction.scope == scope and transaction.kind == kind
        ]
        validation_context = [
            transaction
            for transaction in validation_by_repository.get(repository_id, [])
            if transaction.scope == scope and transaction.kind == kind
        ]
        train_bad = [
            transaction for transaction in train_context if feature in transaction.features
        ]
        validation_bad = [
            transaction
            for transaction in validation_context
            if feature in transaction.features
        ]
        commits = len({event.commit for event in matching_events})
        score = lower_bound * math.log2(corrections + 1)
        score *= 1.0 + 0.05 * min(commits, 5)
        phrase_en = _feature_phrase_en(feature)
        phrase_zh = _feature_phrase_zh(feature)
        patterns.append(
            BadPattern(
                pattern_id="",
                pattern_type="historically_removed",
                repository_id=repository_id,
                repository=f"https://github.com/{spec.repository}",
                commit=spec.commit,
                scope=scope,
                entity_kind=kind,
                name_token=None,
                requires=[],
                feature=feature,
                category=feature_category(feature),
                source_rule_id=None,
                suggested_action="remove_present",
                train_bad_count=len(train_bad),
                train_context_count=len(train_context),
                train_bad_rate=round(len(train_bad) / len(train_context), 6)
                if train_context
                else 0.0,
                validation_bad_count=len(validation_bad),
                validation_context_count=len(validation_context),
                validation_bad_rate=_rate(len(validation_bad), len(validation_context)),
                quality_lower_bound=round(lower_bound, 6),
                history_corrections=corrections,
                history_introductions=introductions,
                history_commits=commits,
                history_correction_confidence=round(confidence, 6),
                history_wilson_lower_bound=round(lower_bound, 6),
                score=round(score, 6),
                severity=(
                    "high" if lower_bound >= 0.6 and commits >= 2 else "medium"
                ),
                pattern_en=(
                    f"Within `{scope}`, {kind} entities should avoid {phrase_en}; "
                    "training history predominantly removes this structure."
                ),
                pattern_zh=(
                    f"在 `{scope}` 范围内，{kind} 实体应避免{phrase_zh}；"
                    "历史训练事件主要表现为删除该结构。"
                ),
                evidence=_snapshot_evidence(
                    train_bad + validation_bad,
                    feature,
                    feature_is_present=True,
                ),
                history_evidence=_history_evidence(
                    matching_events,
                    correction_direction="removed",
                ),
            )
        )
    return patterns, {
        "history_groups_considered": len(grouped),
        "history_groups_rejected_by_quality": rejected_quality,
        "history_groups_rejected_as_good_rule_conflicts": rejected_conflicts,
    }


def mine_bad_patterns(
    specs: list[RepositorySpec],
    rules: list[Rule],
    train_by_repository: dict[str, list[FeatureTransaction]],
    validation_by_repository: dict[str, list[FeatureTransaction]],
    events: list[HistoryEvent],
    minimum_snapshot_occurrences: int = 2,
    minimum_history_corrections: int = 3,
    minimum_history_correction_confidence: float = 0.75,
    minimum_history_wilson_lower_bound: float = 0.3,
) -> tuple[list[BadPattern], dict[str, object]]:
    missing = _missing_expected_patterns(
        rules,
        train_by_repository,
        validation_by_repository,
        minimum_occurrences=minimum_snapshot_occurrences,
    )
    removed, history_diagnostics = _historically_removed_patterns(
        specs,
        rules,
        train_by_repository,
        validation_by_repository,
        events,
        minimum_corrections=minimum_history_corrections,
        minimum_correction_confidence=minimum_history_correction_confidence,
        minimum_wilson_lower_bound=minimum_history_wilson_lower_bound,
    )
    patterns = missing + removed
    patterns.sort(
        key=lambda pattern: (
            pattern.repository_id,
            -pattern.score,
            pattern.pattern_type,
            pattern.scope,
            pattern.feature,
        )
    )
    for index, pattern in enumerate(patterns, start=1):
        pattern.pattern_id = f"CRG-B{index:03d}"
    diagnostics: dict[str, object] = {
        "minimum_snapshot_occurrences": minimum_snapshot_occurrences,
        "minimum_history_corrections": minimum_history_corrections,
        "minimum_history_correction_confidence": minimum_history_correction_confidence,
        "minimum_history_wilson_lower_bound": minimum_history_wilson_lower_bound,
        "missing_expected_count": len(missing),
        "historically_removed_count": len(removed),
        "pattern_count": len(patterns),
        **history_diagnostics,
    }
    return patterns, diagnostics
