from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .models import BadPattern, Rule


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def write_rules(output_dir: Path, rules: list[Rule]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    values = [rule.to_dict() for rule in rules]
    write_json(output_dir / "rules.json", values)
    fields = [
        "rule_id",
        "repository_id",
        "repository",
        "commit",
        "scope",
        "entity_kind",
        "name_token",
        "requires",
        "consequent",
        "category",
        "support_count",
        "applicable_count",
        "confidence",
        "global_confidence",
        "lift",
        "validation_support_count",
        "validation_applicable_count",
        "validation_confidence",
        "validation_wilson_lower_bound",
        "generalization_stability",
        "project_support_count",
        "project_applicable_count",
        "project_confidence",
        "other_project_support_count",
        "other_project_applicable_count",
        "other_project_confidence",
        "project_specificity",
        "history_additions",
        "history_removals",
        "history_commits",
        "history_stability",
        "score",
        "rule_en",
        "rule_zh",
        "evidence",
        "history_evidence",
        "absorbed_rules",
    ]
    with (output_dir / "rules.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for rule in values:
            writer.writerow(
                {
                    key: json.dumps(rule[key], ensure_ascii=False)
                    if key in {"requires", "evidence", "history_evidence", "absorbed_rules"}
                    else rule[key]
                    for key in fields
                }
            )
    markdown = [
        "# Project-Specific Coding Rules",
        "",
        f"Automatically mined rules: {len(rules)}.",
        "",
    ]
    for rule in rules:
        history = (
            f"; history +{rule.history_additions}/-{rule.history_removals}"
            if rule.history_stability is not None
            else ""
        )
        markdown.extend(
            [
                f"## {rule.rule_id} · {rule.repository_id}",
                "",
                f"- Rule: {rule.rule_en}",
                f"- 中文：{rule.rule_zh}",
                f"- Confidence: {rule.confidence:.3f}; validation: "
                f"{rule.validation_confidence if rule.validation_confidence is not None else 'N/A'}{history}",
                f"- Support: {rule.support_count}/{rule.applicable_count}; validation: "
                f"{rule.validation_support_count}/{rule.validation_applicable_count}; lift: {rule.lift:.3f}",
                f"- Validation quality: Wilson lower bound {rule.validation_wilson_lower_bound:.3f}; "
                f"train/validation stability "
                f"{rule.generalization_stability if rule.generalization_stability is not None else 'N/A'}",
                f"- Project specificity: "
                f"{rule.project_specificity if rule.project_specificity is not None else 'N/A'} "
                f"({rule.project_support_count}/{rule.project_applicable_count} in project; "
                f"{rule.other_project_support_count}/{rule.other_project_applicable_count} elsewhere); "
                f"absorbed rules: {len(rule.absorbed_rules)}",
                f"- Scope: `{rule.scope}`; consequent: `{rule.consequent}`",
                f"- Source: [{rule.repository}]({rule.repository}) at `{rule.commit}`",
                "- Evidence: "
                + ", ".join(
                    f"`{item['file']}:{item['line']} ({item['entity_name']})`"
                    for item in rule.evidence
                ),
                "",
            ]
        )
    (output_dir / "rules.md").write_text("\n".join(markdown), encoding="utf-8")


def write_bad_patterns(output_dir: Path, patterns: list[BadPattern]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    values = [pattern.to_dict() for pattern in patterns]
    write_json(output_dir / "bad_patterns.json", values)
    fields = [
        "pattern_id",
        "pattern_type",
        "repository_id",
        "repository",
        "commit",
        "scope",
        "entity_kind",
        "name_token",
        "requires",
        "feature",
        "category",
        "source_rule_id",
        "suggested_action",
        "train_bad_count",
        "train_context_count",
        "train_bad_rate",
        "validation_bad_count",
        "validation_context_count",
        "validation_bad_rate",
        "quality_lower_bound",
        "history_corrections",
        "history_introductions",
        "history_commits",
        "history_correction_confidence",
        "history_wilson_lower_bound",
        "score",
        "severity",
        "pattern_en",
        "pattern_zh",
        "evidence",
        "history_evidence",
    ]
    with (output_dir / "bad_patterns.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for pattern in values:
            writer.writerow(
                {
                    key: json.dumps(pattern[key], ensure_ascii=False)
                    if key in {"requires", "evidence", "history_evidence"}
                    else pattern[key]
                    for key in fields
                }
            )

    markdown = [
        "# Reverse-Mined Bad-Pattern Candidates",
        "",
        f"Automatically mined candidates: {len(patterns)}.",
        "",
        (
            "`missing_expected` denotes repeated omissions relative to a strong "
            "positive rule; `historically_removed` denotes structures repeatedly "
            "removed in training history. Historical-removal items are candidates "
            "with traceable evidence, not manually assigned defect labels."
        ),
        "",
    ]
    for pattern in patterns:
        validation_rate = (
            f"{pattern.validation_bad_rate:.3f}"
            if pattern.validation_bad_rate is not None
            else "N/A"
        )
        history_direction = (
            f"{pattern.history_correction_confidence:.3f}"
            if pattern.history_correction_confidence is not None
            else "N/A"
        )
        evidence = ", ".join(
            f"`{item['file']}:{item['line']} ({item['entity_name']})`"
            for item in pattern.evidence
        ) or "N/A"
        markdown.extend(
            [
                f"## {pattern.pattern_id} · {pattern.repository_id}",
                "",
                f"- Type: `{pattern.pattern_type}`; severity: `{pattern.severity}`; "
                f"suggested action: `{pattern.suggested_action}`",
                f"- Pattern: {pattern.pattern_en}",
                f"- 中文：{pattern.pattern_zh}",
                f"- Snapshot anomaly rate: {pattern.train_bad_count}/"
                f"{pattern.train_context_count} ({pattern.train_bad_rate:.3f}) in train; "
                f"{pattern.validation_bad_count}/{pattern.validation_context_count} "
                f"({validation_rate}) in validation",
                f"- Quality lower bound: {pattern.quality_lower_bound:.3f}; "
                f"history correction direction: {pattern.history_corrections}/"
                f"{pattern.history_corrections + pattern.history_introductions} "
                f"({history_direction}); history Wilson lower bound: "
                f"{pattern.history_wilson_lower_bound:.3f}",
                f"- Scope: `{pattern.scope}`; entity: `{pattern.entity_kind}`; "
                f"feature: `{pattern.feature}`; source rule: "
                f"`{pattern.source_rule_id or 'N/A'}`",
                f"- Source: [{pattern.repository}]({pattern.repository}) at "
                f"`{pattern.commit}`",
                f"- Snapshot evidence: {evidence}",
                f"- History evidence entries: {len(pattern.history_evidence)}",
                "",
            ]
        )
    (output_dir / "bad_patterns.md").write_text(
        "\n".join(markdown), encoding="utf-8"
    )


def write_metrics_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
