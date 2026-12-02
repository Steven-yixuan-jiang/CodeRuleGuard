from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict
from typing import Iterable

from .ast_features import feature_category, feature_is_eligible, feature_value, name_tokens
from .models import FeatureTransaction, HistoryEvent, RepositorySpec, Rule


def deterministic_split(path: str) -> str:
    digest = hashlib.sha256(path.encode("utf-8")).digest()
    if digest[0] < 38:
        return "test"
    if digest[0] < 102:
        return "validation"
    return "train"


def split_transactions(
    transactions: Iterable[FeatureTransaction],
) -> tuple[list[FeatureTransaction], list[FeatureTransaction], list[FeatureTransaction]]:
    train: list[FeatureTransaction] = []
    validation: list[FeatureTransaction] = []
    test: list[FeatureTransaction] = []
    for transaction in transactions:
        split = deterministic_split(transaction.path)
        {"train": train, "validation": validation, "test": test}[split].append(transaction)
    return train, validation, test


def wilson_lower_bound(successes: int, total: int, z: float = 1.96) -> float:
    """Return the lower bound of a Wilson score interval for a binomial rate."""
    if total <= 0:
        return 0.0
    proportion = successes / total
    z_squared = z * z
    denominator = 1.0 + z_squared / total
    centre = proportion + z_squared / (2.0 * total)
    margin = z * math.sqrt(
        proportion * (1.0 - proportion) / total
        + z_squared / (4.0 * total * total)
    )
    return max(0.0, (centre - margin) / denominator)


def transaction_matches(rule: Rule, transaction: FeatureTransaction) -> bool:
    if transaction.repository_id != rule.repository_id:
        return False
    if transaction.scope != rule.scope or transaction.kind != rule.entity_kind:
        return False
    if rule.name_token and rule.name_token not in name_tokens(transaction.name):
        return False
    return set(rule.requires).issubset(transaction.features)


def _feature_description_en(feature: str) -> str:
    category = feature_category(feature)
    value = feature_value(feature)
    if category == "annotation":
        return "retain parameter or return type annotations"
    if category == "async":
        return "use `async def`"
    if category == "base":
        return f"inherit `{value}`"
    if category == "decorator":
        return f"use the `{value}` decorator"
    if category == "import":
        return f"import `{value}`"
    if category == "call":
        return f"call `{value}`"
    if category == "export":
        return "maintain an explicit `__all__` export list"
    return f"contain `{feature}`"


def _feature_description_zh(feature: str) -> str:
    category = feature_category(feature)
    value = feature_value(feature)
    if category == "annotation":
        return "保留参数或返回值类型标注"
    if category == "async":
        return "使用 `async def`"
    if category == "base":
        return f"继承 `{value}`"
    if category == "decorator":
        return f"使用 `{value}` 装饰器"
    if category == "import":
        return f"导入 `{value}`"
    if category == "call":
        return f"调用 `{value}`"
    if category == "export":
        return "显式维护 `__all__` 导出列表"
    return f"包含 `{feature}`"


def render_rule_text(rule: Rule) -> tuple[str, str]:
    kind_en = {"module": "modules", "class": "classes", "function": "functions"}[rule.entity_kind]
    kind_zh = {"module": "模块", "class": "类", "function": "函数"}[rule.entity_kind]
    qualifiers_en: list[str] = []
    qualifiers_zh: list[str] = []
    if rule.name_token:
        qualifiers_en.append(f"whose names contain `{rule.name_token}`")
        qualifiers_zh.append(f"名称包含 `{rule.name_token}` 的")
    if rule.requires:
        required_en = ", ".join(_feature_description_en(item) for item in rule.requires)
        required_zh = "、".join(_feature_description_zh(item) for item in rule.requires)
        qualifiers_en.append(f"that already {required_en}")
        qualifiers_zh.append(f"已经{required_zh}的")
    context_en = " ".join(qualifiers_en)
    context_zh = "".join(qualifiers_zh)
    rule_en = (
        f"Within `{rule.scope}`, {kind_en} {context_en} should "
        f"{_feature_description_en(rule.consequent)}."
    ).replace("  ", " ")
    rule_zh = (
        f"在 `{rule.scope}` 范围内，{context_zh}{kind_zh}应"
        f"{_feature_description_zh(rule.consequent)}。"
    )
    return rule_en, rule_zh


def _evidence(
    transactions: Iterable[FeatureTransaction],
    consequent: str,
    limit: int = 5,
) -> list[dict[str, object]]:
    values = []
    for transaction in sorted(transactions, key=lambda item: (item.path, item.lineno, item.name)):
        if consequent not in transaction.features:
            continue
        values.append(
            {
                "file": transaction.path,
                "line": transaction.feature_lines.get(consequent, transaction.lineno),
                "entity_kind": transaction.kind,
                "entity_name": transaction.name,
            }
        )
        if len(values) >= limit:
            break
    return values


def _make_rule(
    spec: RepositorySpec,
    scope: str,
    kind: str,
    name_token: str | None,
    requires: list[str],
    consequent: str,
    group: list[FeatureTransaction],
    global_transactions: list[FeatureTransaction],
    validation_transactions: list[FeatureTransaction],
) -> Rule:
    applicable = [
        transaction
        for transaction in group
        if (not name_token or name_token in name_tokens(transaction.name))
        and set(requires).issubset(transaction.features)
    ]
    support = [transaction for transaction in applicable if consequent in transaction.features]
    global_kind = [transaction for transaction in global_transactions if transaction.kind == kind]
    global_support = [transaction for transaction in global_kind if consequent in transaction.features]
    confidence = len(support) / len(applicable)
    global_confidence = len(global_support) / len(global_kind) if global_kind else 0.0
    lift = confidence / global_confidence if global_confidence else confidence
    validation_applicable = [
        transaction
        for transaction in validation_transactions
        if transaction.scope == scope
        and transaction.kind == kind
        and (not name_token or name_token in name_tokens(transaction.name))
        and set(requires).issubset(transaction.features)
    ]
    validation_support = [
        transaction
        for transaction in validation_applicable
        if consequent in transaction.features
    ]
    validation_confidence = (
        len(validation_support) / len(validation_applicable)
        if validation_applicable
        else None
    )
    validation_wilson = wilson_lower_bound(
        len(validation_support),
        len(validation_applicable),
    )
    generalization_stability = (
        1.0 - abs(confidence - validation_confidence)
        if validation_confidence is not None
        else None
    )
    score = confidence * math.log2(len(support) + 1)
    score *= 1.0 + min(lift, 3.0) / 5.0
    if scope == "tests" or scope.startswith(("tests/", "testing/")):
        score *= 0.82
    if validation_confidence is not None:
        score *= 0.75 + 0.5 * validation_wilson
        assert generalization_stability is not None
        score *= 0.8 + 0.2 * generalization_stability
    else:
        score *= 0.75
    rule = Rule(
        rule_id="",
        repository_id=spec.id,
        repository=f"https://github.com/{spec.repository}",
        commit=spec.commit,
        scope=scope,
        entity_kind=kind,
        name_token=name_token,
        requires=requires,
        consequent=consequent,
        category=feature_category(consequent),
        support_count=len(support),
        applicable_count=len(applicable),
        confidence=round(confidence, 6),
        global_confidence=round(global_confidence, 6),
        lift=round(lift, 6),
        validation_support_count=len(validation_support),
        validation_applicable_count=len(validation_applicable),
        validation_confidence=(
            round(validation_confidence, 6)
            if validation_confidence is not None
            else None
        ),
        validation_wilson_lower_bound=round(validation_wilson, 6),
        generalization_stability=(
            round(generalization_stability, 6)
            if generalization_stability is not None
            else None
        ),
        score=round(score, 6),
        evidence=_evidence(support, consequent),
    )
    rule.rule_en, rule.rule_zh = render_rule_text(rule)
    return rule


def mine_candidate_rules(
    spec: RepositorySpec,
    train_transactions: list[FeatureTransaction],
    validation_transactions: list[FeatureTransaction],
) -> list[Rule]:
    groups: dict[tuple[str, str], list[FeatureTransaction]] = defaultdict(list)
    for transaction in train_transactions:
        groups[(transaction.scope, transaction.kind)].append(transaction)

    candidates: dict[tuple[object, ...], Rule] = {}
    for (scope, kind), group in groups.items():
        if len(group) < 4:
            continue
        feature_counts = Counter(
            feature
            for transaction in group
            for feature in transaction.features
            if feature_is_eligible(feature)
        )

        for feature, count in feature_counts.items():
            confidence = count / len(group)
            if feature_category(feature) == "call":
                continue
            if count >= 3 and confidence >= 0.65:
                rule = _make_rule(
                    spec,
                    scope,
                    kind,
                    None,
                    [],
                    feature,
                    group,
                    train_transactions,
                    validation_transactions,
                )
                candidates[(scope, kind, None, (), feature)] = rule

        token_groups: dict[str, list[FeatureTransaction]] = defaultdict(list)
        for transaction in group:
            for token in name_tokens(transaction.name):
                token_groups[token].append(transaction)
        for token, token_group in token_groups.items():
            if len(token_group) < 3:
                continue
            token_counts = Counter(
                feature
                for transaction in token_group
                for feature in transaction.features
                if feature_is_eligible(feature)
            )
            for feature, count in token_counts.items():
                if count >= 3 and count / len(token_group) >= 0.75:
                    rule = _make_rule(
                        spec,
                        scope,
                        kind,
                        token,
                        [],
                        feature,
                        group,
                        train_transactions,
                        validation_transactions,
                    )
                    if rule.lift >= 1.05:
                        candidates[(scope, kind, token, (), feature)] = rule

        eligible_features = [feature for feature, count in feature_counts.items() if count >= 3]
        for antecedent in eligible_features:
            antecedent_group = [item for item in group if antecedent in item.features]
            if len(antecedent_group) < 4:
                continue
            consequent_counts = Counter(
                feature
                for transaction in antecedent_group
                for feature in transaction.features
                if feature != antecedent and feature_is_eligible(feature)
            )
            for consequent, count in consequent_counts.items():
                if count < 3 or count / len(antecedent_group) < 0.75:
                    continue
                rule = _make_rule(
                    spec,
                    scope,
                    kind,
                    None,
                    [antecedent],
                    consequent,
                    group,
                    train_transactions,
                    validation_transactions,
                )
                if rule.lift >= 1.05:
                    candidates[(scope, kind, None, (antecedent,), consequent)] = rule

    return sorted(candidates.values(), key=lambda rule: (-rule.score, rule.scope, rule.consequent))


def _history_matches(rule: Rule, event: HistoryEvent) -> bool:
    if event.repository_id != rule.repository_id:
        return False
    if event.scope != rule.scope or event.kind != rule.entity_kind:
        return False
    if event.feature != rule.consequent:
        return False
    if rule.name_token and rule.name_token not in name_tokens(event.name):
        return False
    return not rule.requires


def attach_history(rules: list[Rule], events: list[HistoryEvent]) -> None:
    for rule in rules:
        matching = [event for event in events if event.split == "train" and _history_matches(rule, event)]
        additions = [event for event in matching if event.direction == "added"]
        removals = [event for event in matching if event.direction == "removed"]
        if not matching:
            continue
        rule.history_additions = len(additions)
        rule.history_removals = len(removals)
        rule.history_commits = len({event.commit for event in matching})
        rule.history_stability = round((len(additions) + 1) / (len(matching) + 2), 6)
        rule.history_evidence = [event.to_dict() for event in (additions + removals)[:5]]
        temporal_factor = 0.9 + 0.2 * rule.history_stability
        activity_factor = 1.0 + min(rule.history_commits, 5) * 0.02
        rule.score = round(rule.score * temporal_factor * activity_factor, 6)


def attach_project_specificity(
    rules: list[Rule],
    transactions_by_repository: dict[str, list[FeatureTransaction]],
    specificity_weight: float = 0.05,
) -> None:
    """Compare consequent prevalence in one repository with all other repositories."""
    totals: Counter[tuple[str, str]] = Counter()
    feature_counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for repository_id, transactions in transactions_by_repository.items():
        for transaction in transactions:
            key = (repository_id, transaction.kind)
            totals[key] += 1
            feature_counts[key].update(transaction.features)

    repositories = sorted(transactions_by_repository)
    for rule in rules:
        project_key = (rule.repository_id, rule.entity_kind)
        project_applicable = totals[project_key]
        project_support = feature_counts[project_key][rule.consequent]
        other_applicable = sum(
            totals[(repository_id, rule.entity_kind)]
            for repository_id in repositories
            if repository_id != rule.repository_id
        )
        other_support = sum(
            feature_counts[(repository_id, rule.entity_kind)][rule.consequent]
            for repository_id in repositories
            if repository_id != rule.repository_id
        )
        project_confidence = (
            project_support / project_applicable if project_applicable else None
        )
        other_confidence = other_support / other_applicable if other_applicable else None
        project_smoothed = (project_support + 1) / (project_applicable + 2)
        other_smoothed = (other_support + 1) / (other_applicable + 2)
        specificity = project_smoothed / other_smoothed

        rule.project_support_count = project_support
        rule.project_applicable_count = project_applicable
        rule.project_confidence = (
            round(project_confidence, 6) if project_confidence is not None else None
        )
        rule.other_project_support_count = other_support
        rule.other_project_applicable_count = other_applicable
        rule.other_project_confidence = (
            round(other_confidence, 6) if other_confidence is not None else None
        )
        rule.project_specificity = round(specificity, 6)
        specificity_factor = (
            1.0 - specificity_weight
            + specificity_weight * min(specificity, 3.0)
        )
        rule.score = round(rule.score * specificity_factor, 6)


def quality_filter_rules(
    candidates: Iterable[Rule],
    min_validation_applicable: int = 3,
    min_wilson_lower_bound: float = 0.4,
) -> list[Rule]:
    """Apply train/validation-only quality gates before redundancy pruning."""
    eligible: list[Rule] = []
    for rule in candidates:
        wilson = wilson_lower_bound(
            rule.validation_support_count,
            rule.validation_applicable_count,
        )
        rule.validation_wilson_lower_bound = round(wilson, 6)
        if rule.validation_confidence is not None:
            rule.generalization_stability = round(
                1.0 - abs(rule.confidence - rule.validation_confidence),
                6,
            )
        if (
            rule.validation_applicable_count < min_validation_applicable
            or rule.validation_confidence is None
            or rule.confidence < 0.75
            or rule.validation_confidence < 0.75
            or wilson < min_wilson_lower_bound
        ):
            continue
        eligible.append(rule)
    return eligible


def _rule_signature(rule: Rule) -> str:
    name = rule.name_token or "*"
    requires = ",".join(sorted(rule.requires)) or "*"
    return (
        f"{rule.repository_id}:{rule.scope}:{rule.entity_kind}:"
        f"name={name}:requires={requires}->{rule.consequent}"
    )


def _quality_key(rule: Rule) -> tuple[float, float, float, float, int, int, str]:
    return (
        rule.score,
        rule.validation_wilson_lower_bound,
        rule.generalization_stability or 0.0,
        rule.project_specificity or 0.0,
        rule.validation_applicable_count,
        rule.support_count,
        rule.rule_en,
    )


def _absorb_rule(winner: Rule, loser: Rule) -> None:
    winner.absorbed_rules = sorted(
        set(winner.absorbed_rules + loser.absorbed_rules + [_rule_signature(loser)])
    )


def _antecedent_is_strict_subset(general: Rule, specific: Rule) -> bool:
    if general.name_token is not None and general.name_token != specific.name_token:
        return False
    if not set(general.requires).issubset(specific.requires):
        return False
    return (
        general.name_token != specific.name_token
        or set(general.requires) != set(specific.requires)
    )


def _general_rule_is_comparable(
    general: Rule,
    specific: Rule,
    tolerance: float,
) -> bool:
    if general.validation_applicable_count < specific.validation_applicable_count:
        return False
    if general.confidence + tolerance < specific.confidence:
        return False
    if (
        general.validation_wilson_lower_bound + tolerance
        < specific.validation_wilson_lower_bound
    ):
        return False
    if (
        (general.generalization_stability or 0.0) + tolerance
        < (specific.generalization_stability or 0.0)
    ):
        return False
    return True


def prune_redundant_rules(
    candidates: Iterable[Rule],
    dominance_tolerance: float = 0.02,
) -> tuple[list[Rule], dict[str, int]]:
    """Collapse reciprocal associations and remove covered, similarly strong rules."""
    rules = list(candidates)
    removed: set[int] = set()
    reciprocal_pruned = 0
    direction_index = {
        (
            rule.repository_id,
            rule.scope,
            rule.entity_kind,
            rule.name_token,
            rule.requires[0],
            rule.consequent,
        ): rule
        for rule in rules
        if len(rule.requires) == 1
    }
    for rule in sorted(rules, key=_rule_signature):
        if id(rule) in removed or len(rule.requires) != 1:
            continue
        inverse = direction_index.get(
            (
                rule.repository_id,
                rule.scope,
                rule.entity_kind,
                rule.name_token,
                rule.consequent,
                rule.requires[0],
            )
        )
        if inverse is None or inverse is rule or id(inverse) in removed:
            continue
        winner = max((rule, inverse), key=_quality_key)
        loser = inverse if winner is rule else rule
        _absorb_rule(winner, loser)
        removed.add(id(loser))
        reciprocal_pruned += 1

    remaining = [rule for rule in rules if id(rule) not in removed]
    dominated_pruned = 0
    groups: dict[tuple[str, str, str, str], list[Rule]] = defaultdict(list)
    for rule in remaining:
        groups[
            (rule.repository_id, rule.scope, rule.entity_kind, rule.consequent)
        ].append(rule)
    for group in groups.values():
        specifics = sorted(
            group,
            key=lambda rule: (
                -(len(rule.requires) + int(rule.name_token is not None)),
                _rule_signature(rule),
            ),
        )
        for specific in specifics:
            if id(specific) in removed:
                continue
            generals = [
                general
                for general in group
                if general is not specific
                and id(general) not in removed
                and _antecedent_is_strict_subset(general, specific)
                and _general_rule_is_comparable(
                    general,
                    specific,
                    dominance_tolerance,
                )
            ]
            if not generals:
                continue
            winner = max(generals, key=_quality_key)
            _absorb_rule(winner, specific)
            removed.add(id(specific))
            dominated_pruned += 1

    prepared = [rule for rule in remaining if id(rule) not in removed]
    diagnostics = {
        "eligible_before_pruning": len(rules),
        "reciprocal_pruned": reciprocal_pruned,
        "dominated_pruned": dominated_pruned,
        "eligible_after_pruning": len(prepared),
    }
    return prepared, diagnostics


def select_rules(
    candidates: list[Rule],
    per_repository: int = 12,
    min_validation_applicable: int = 3,
    min_wilson_lower_bound: float = 0.4,
    dominance_tolerance: float = 0.02,
    prepared: bool = False,
) -> list[Rule]:
    if not prepared:
        candidates = quality_filter_rules(
            candidates,
            min_validation_applicable=min_validation_applicable,
            min_wilson_lower_bound=min_wilson_lower_bound,
        )
        candidates, _ = prune_redundant_rules(
            candidates,
            dominance_tolerance=dominance_tolerance,
        )
    selected: list[Rule] = []
    by_repository: dict[str, list[Rule]] = defaultdict(list)
    for rule in candidates:
        by_repository[rule.repository_id].append(rule)
    for repository_id in sorted(by_repository):
        rules = sorted(by_repository[repository_id], key=lambda rule: (-rule.score, rule.rule_en))
        category_counts: Counter[str] = Counter()
        consequent_counts: Counter[str] = Counter()
        repository_selection: list[Rule] = []
        for rule in rules:
            if category_counts[rule.category] >= 3:
                continue
            if consequent_counts[rule.consequent] >= 2:
                continue
            repository_selection.append(rule)
            category_counts[rule.category] += 1
            consequent_counts[rule.consequent] += 1
            if len(repository_selection) >= per_repository:
                break
        if len(repository_selection) < per_repository:
            for rule in rules:
                if rule in repository_selection:
                    continue
                repository_selection.append(rule)
                if len(repository_selection) >= per_repository:
                    break
        selected.extend(repository_selection)
    selected.sort(key=lambda rule: (rule.repository_id, -rule.score, rule.rule_en))
    for index, rule in enumerate(selected, start=1):
        rule.rule_id = f"CRG-{index:03d}"
    return selected


def ablation_summary(
    candidates: list[Rule],
    quality_candidates: list[Rule] | None = None,
    prepared_candidates: list[Rule] | None = None,
) -> list[dict[str, object]]:
    settings = [
        ("scoped_frequency", lambda rule: rule.name_token is None and not rule.requires),
        (
            "scoped_frequency_strict",
            lambda rule: rule.name_token is None
            and not rule.requires
            and rule.confidence >= 0.75,
        ),
        ("contextual_association", lambda rule: rule.name_token is not None or bool(rule.requires)),
        ("all_static_candidates", lambda rule: True),
        ("history_validated", lambda rule: rule.history_commits > 0),
    ]
    named_values = [
        (
            name,
            [
                rule
                for rule in candidates
                if predicate(rule) and rule.validation_confidence is not None
            ],
        )
        for name, predicate in settings
    ]
    if quality_candidates is not None:
        named_values.append(("quality_filtered", quality_candidates))
    if prepared_candidates is not None:
        named_values.append(("quality_filtered_deduplicated", prepared_candidates))

    rows: list[dict[str, object]] = []
    for name, values in named_values:
        weighted_total = sum(rule.validation_applicable_count for rule in values)
        weighted_correct = sum(rule.validation_support_count for rule in values)
        rows.append(
            {
                "setting": name,
                "rule_count": len(values),
                "validation_applicable": weighted_total,
                "validation_support": weighted_correct,
                "validation_confidence": (
                    round(weighted_correct / weighted_total, 6)
                    if weighted_total
                    else None
                ),
                "mean_lift": round(sum(rule.lift for rule in values) / len(values), 6) if values else None,
            }
        )
    return rows
