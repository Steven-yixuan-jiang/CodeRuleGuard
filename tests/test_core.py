from __future__ import annotations

import ast
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.ast_features import analyze_source
from coderuleguard.bad_patterns import (
    bad_pattern_matches,
    load_bad_patterns,
    mine_bad_patterns,
)
from coderuleguard.data import find_repository_root
from coderuleguard.evaluation import evaluate_bad_patterns
from coderuleguard.history import _transaction_groups
from coderuleguard.miner import (
    attach_project_specificity,
    deterministic_split,
    prune_redundant_rules,
    quality_filter_rules,
    select_rules,
    wilson_lower_bound,
)
from coderuleguard.models import (
    BadPattern,
    FeatureTransaction,
    HistoryEvent,
    RepositorySpec,
    Rule,
)
from coderuleguard.mutation import mutate_source
from coderuleguard.output import write_bad_patterns
from coderuleguard.repairs import (
    DEFAULT_CONTEXT_WINDOW_TOKENS,
    DEFAULT_MAX_CONTEXT_CHARACTERS,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DeterministicRepairClient,
    OpenAICompatibleRepairClient,
    RepairCandidate,
    RepairEdit,
    collect_repair_targets,
    generate_llm_repair,
    select_repair_target,
)
from coderuleguard.reviewer import review_bad_patterns, review_diff, review_source
from scripts.serve_demo import (
    repair_client_metadata,
    select_demo_examples,
    select_repair_client,
)


def make_rule(**overrides: object) -> Rule:
    values = {
        "rule_id": "CRG-T01",
        "repository_id": "demo",
        "repository": "https://example.test/demo",
        "commit": "0" * 40,
        "scope": "pkg",
        "entity_kind": "function",
        "name_token": None,
        "requires": [],
        "consequent": "annotation",
        "category": "annotation",
        "support_count": 4,
        "applicable_count": 4,
        "confidence": 1.0,
        "global_confidence": 0.5,
        "lift": 2.0,
        "validation_support_count": 3,
        "validation_applicable_count": 3,
        "validation_confidence": 1.0,
        "validation_wilson_lower_bound": 0.438494,
        "generalization_stability": 1.0,
        "score": 1.0,
        "rule_en": "Functions should be annotated.",
        "rule_zh": "函数应使用类型标注。",
    }
    values.update(overrides)
    return Rule(**values)


def make_transaction(
    features: set[str],
    *,
    repository_id: str = "demo",
    path: str = "pkg/example.py",
    scope: str = "pkg",
    kind: str = "function",
    name: str = "build_value",
    lineno: int = 1,
) -> FeatureTransaction:
    return FeatureTransaction(
        repository_id=repository_id,
        path=path,
        scope=scope,
        kind=kind,
        name=name,
        lineno=lineno,
        features=features,
    )


def make_history_event(
    direction: str,
    *,
    feature: str = "call:legacy_api",
    split: str = "train",
    commit: str = "1" * 40,
) -> HistoryEvent:
    return HistoryEvent(
        repository_id="demo",
        commit=commit,
        parent="0" * 40,
        path="pkg/example.py",
        direction=direction,
        kind="function",
        name="build_value",
        scope="pkg",
        feature=feature,
        entity_existed=True,
        split=split,
        line=1,
    )


def make_bad_pattern(**overrides: object) -> BadPattern:
    values = {
        "pattern_id": "CRG-B001",
        "pattern_type": "missing_expected",
        "repository_id": "demo",
        "repository": "https://example.test/demo",
        "commit": "0" * 40,
        "scope": "pkg",
        "entity_kind": "function",
        "name_token": None,
        "requires": [],
        "feature": "annotation",
        "category": "annotation",
        "source_rule_id": "CRG-T01",
        "suggested_action": "restore_missing",
        "train_bad_count": 2,
        "train_context_count": 4,
        "train_bad_rate": 0.5,
        "validation_bad_count": 0,
        "validation_context_count": 3,
        "validation_bad_rate": 0.0,
        "quality_lower_bound": 0.438494,
        "history_corrections": 0,
        "history_introductions": 0,
        "history_commits": 0,
        "history_correction_confidence": None,
        "history_wilson_lower_bound": 0.0,
        "score": 1.0,
        "severity": "medium",
        "pattern_en": "Repeatedly missing type annotations.",
        "pattern_zh": "反复缺少类型标注。",
    }
    values.update(overrides)
    return BadPattern(**values)


class FakeRepairClient:
    model = "fake-repair-model"

    def __init__(self, replacement: str, explanation: str = "Minimal repair."):
        self.replacement = replacement
        self.explanation = explanation

    def propose(self, target: object, snippet: str) -> tuple[str, str]:
        return self.replacement, self.explanation


class AstFeatureTests(unittest.TestCase):
    def test_qwen_repair_defaults_match_8k_service_budget(self) -> None:
        client = OpenAICompatibleRepairClient(
            "http://127.0.0.1:1/v1",
            "test-key",
            "qwen3-8b-sat",
        )
        self.assertEqual(client.context_window_tokens, DEFAULT_CONTEXT_WINDOW_TOKENS)
        self.assertEqual(client.max_tokens, DEFAULT_MAX_OUTPUT_TOKENS)
        self.assertEqual(client.provider, "openai_compatible")
        self.assertEqual(DEFAULT_MAX_CONTEXT_CHARACTERS, 7200)

    def test_demo_can_expose_and_select_both_repair_providers(self) -> None:
        qwen = OpenAICompatibleRepairClient(
            "http://127.0.0.1:1/v1",
            "test-key",
            "qwen3-8b-sat",
        )
        deterministic = DeterministicRepairClient()
        clients = {"qwen": qwen, "deterministic": deterministic}

        qwen_metadata = repair_client_metadata("qwen", qwen)
        deterministic_metadata = repair_client_metadata(
            "deterministic",
            deterministic,
        )
        self.assertEqual(qwen_metadata["model"], "qwen3-8b-sat")
        self.assertEqual(qwen_metadata["context_window_tokens"], 8192)
        self.assertEqual(deterministic_metadata["model"], "deterministic-ast")
        self.assertIs(select_repair_client(clients, "qwen")[1], qwen)
        self.assertIs(
            select_repair_client(clients, "deterministic")[1],
            deterministic,
        )
        self.assertIs(select_repair_client(clients, None)[1], qwen)
        with self.assertRaisesRegex(ValueError, "unknown repair provider"):
            select_repair_client(clients, "missing")

    def test_decorator_is_not_counted_as_body_call(self) -> None:
        source = "@app.get('/')\ndef endpoint() -> dict:\n    return client.get('/')\n"
        transaction = next(
            item for item in analyze_source("demo", "pkg/api.py", source) if item.kind == "function"
        )
        self.assertIn("decorator:app.get", transaction.features)
        self.assertIn("call:client.get", transaction.features)
        self.assertNotIn("call:app.get", transaction.features)

    def test_reviewer_detects_missing_annotation(self) -> None:
        rule = make_rule()
        findings = review_source("demo", "pkg/api.py", "def endpoint(value):\n    return value\n", [rule])
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].rule_id, "CRG-T01")

    def test_mutation_targets_duplicate_entity_by_line(self) -> None:
        source = (
            "class Model(BaseModel):\n"
            "    value = 1\n\n"
            "class Model(BaseModel):\n"
            "    value = Field()\n"
        )
        transactions = analyze_source("demo", "pkg/models.py", source)
        target = [
            item
            for item in transactions
            if item.kind == "class" and "call:Field" in item.features
        ][0]
        rule = make_rule(
            entity_kind="class",
            requires=["call:Field"],
            consequent="base:BaseModel",
            category="base",
        )
        mutated = mutate_source(source, target, rule)
        self.assertIsNotNone(mutated)
        classes = [item for item in analyze_source("demo", "pkg/models.py", mutated or "") if item.kind == "class"]
        plain = [item for item in classes if "call:Field" not in item.features][0]
        field_model = [item for item in classes if "call:Field" in item.features][0]
        self.assertIn("base:BaseModel", plain.features)
        self.assertNotIn("base:BaseModel", field_model.features)

    def test_call_mutation_preserves_nested_antecedent(self) -> None:
        source = "def build():\n    return SchemaValidator(core_schema.int_schema())\n"
        transaction = next(
            item
            for item in analyze_source("demo", "pkg/models.py", source)
            if item.kind == "function"
        )
        rule = make_rule(
            requires=["call:core_schema.int_schema"],
            consequent="call:SchemaValidator",
            category="call",
        )
        mutated = mutate_source(source, transaction, rule)
        self.assertIsNotNone(mutated)
        mutated_transaction = next(
            item
            for item in analyze_source("demo", "pkg/models.py", mutated or "")
            if item.kind == "function"
        )
        self.assertIn("call:core_schema.int_schema", mutated_transaction.features)
        self.assertNotIn("call:SchemaValidator", mutated_transaction.features)
        findings = review_source("demo", "pkg/models.py", mutated or "", [rule])
        self.assertEqual(len(findings), 1)

    def test_relative_import_is_extracted_and_mutated(self) -> None:
        source = "from . import compat, cookies\n"
        transaction = analyze_source("demo", "pkg/api.py", source)[0]
        self.assertIn("import:compat", transaction.features)
        self.assertIn("import:cookies", transaction.features)
        rule = make_rule(
            entity_kind="module",
            consequent="import:compat",
            category="import",
        )
        mutated = mutate_source(source, transaction, rule)
        self.assertIsNotNone(mutated)
        features = analyze_source("demo", "pkg/api.py", mutated or "")[0].features
        self.assertNotIn("import:compat", features)
        self.assertIn("import:cookies", features)

    def test_import_mutation_keeps_conditional_suite_valid(self) -> None:
        source = (
            "from typing import TYPE_CHECKING\n"
            "if TYPE_CHECKING:\n"
            "    from demo import TypeOnly\n"
            "value = 1\n"
        )
        transaction = analyze_source("demo", "pkg/api.py", source)[0]
        rule = make_rule(entity_kind="module", consequent="import:demo", category="import")
        mutated = mutate_source(source, transaction, rule)
        self.assertIsNotNone(mutated)
        self.assertIn("pass", mutated or "")
        ast.parse(mutated or "")

    def test_file_split_is_deterministic(self) -> None:
        self.assertEqual(deterministic_split("pkg/a.py"), deterministic_split("pkg/a.py"))

    def test_file_split_has_three_partitions(self) -> None:
        observed = {deterministic_split(f"pkg/{index}.py") for index in range(100)}
        self.assertEqual(observed, {"train", "validation", "test"})

    def test_file_split_keeps_test_partition_and_expands_validation(self) -> None:
        paths = [f"pkg/{index}.py" for index in range(1000)]
        counts = Counter(deterministic_split(path) for path in paths)
        self.assertGreater(counts["validation"], counts["test"])
        self.assertGreater(counts["train"], counts["validation"])

    def test_rule_selection_does_not_backfill_weak_validation(self) -> None:
        strong = make_rule(rule_id="", repository_id="demo", score=2.0)
        weak = make_rule(
            rule_id="",
            repository_id="demo",
            consequent="async",
            category="async",
            validation_support_count=7,
            validation_applicable_count=10,
            validation_confidence=0.7,
            score=1.0,
        )
        selected = select_rules([strong, weak], per_repository=2)
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0].consequent, "annotation")

    def test_wilson_lower_bound_for_three_successes(self) -> None:
        self.assertAlmostEqual(wilson_lower_bound(3, 3), 0.438494, places=6)

    def test_quality_filter_requires_three_validation_examples(self) -> None:
        rule = make_rule(
            validation_support_count=2,
            validation_applicable_count=2,
        )
        self.assertEqual(quality_filter_rules([rule]), [])

    def test_reciprocal_rules_are_merged(self) -> None:
        forward = make_rule(
            rule_id="",
            requires=["async"],
            consequent="annotation",
            score=2.0,
        )
        reverse = make_rule(
            rule_id="",
            requires=["annotation"],
            consequent="async",
            category="async",
            score=1.0,
        )
        prepared, diagnostics = prune_redundant_rules([forward, reverse])
        self.assertEqual(prepared, [forward])
        self.assertEqual(diagnostics["reciprocal_pruned"], 1)
        self.assertEqual(len(forward.absorbed_rules), 1)

    def test_general_rule_absorbs_dominated_specific_rule(self) -> None:
        general = make_rule(rule_id="", score=2.0)
        specific = make_rule(
            rule_id="",
            requires=["async"],
            score=1.5,
        )
        prepared, diagnostics = prune_redundant_rules([general, specific])
        self.assertEqual(prepared, [general])
        self.assertEqual(diagnostics["dominated_pruned"], 1)
        self.assertEqual(len(general.absorbed_rules), 1)

    def test_project_specificity_compares_other_repositories(self) -> None:
        def transaction(repository_id: str, path: str, features: set[str]) -> FeatureTransaction:
            return FeatureTransaction(
                repository_id=repository_id,
                path=path,
                scope="pkg",
                kind="function",
                name="run",
                lineno=1,
                features=features,
            )

        rule = make_rule(rule_id="", repository_id="demo")
        transactions = {
            "demo": [
                transaction("demo", f"pkg/{index}.py", {"annotation"})
                for index in range(3)
            ],
            "other": [
                transaction(
                    "other",
                    f"pkg/{index}.py",
                    {"annotation"} if index == 0 else set(),
                )
                for index in range(4)
            ],
        }
        attach_project_specificity([rule], transactions)
        self.assertGreater(rule.project_specificity or 0.0, 1.0)
        self.assertEqual(rule.project_support_count, 3)
        self.assertEqual(rule.other_project_support_count, 1)

    def test_diff_review_reports_only_new_findings(self) -> None:
        rule = make_rule()
        before = "def endpoint(value: int) -> int:\n    return value\n"
        after = "def endpoint(value):\n    return value\n"
        findings = review_diff("demo", "pkg/api.py", before, after, [rule])
        self.assertEqual([finding.rule_id for finding in findings], ["CRG-T01"])
        unchanged = review_diff("demo", "pkg/api.py", after, after, [rule])
        self.assertEqual(unchanged, [])

    def test_diff_review_distinguishes_duplicate_names(self) -> None:
        rule = make_rule()
        before = (
            "class First:\n"
            "    def run(self):\n"
            "        return 1\n\n"
            "class Second:\n"
            "    def run(self: object):\n"
            "        return 2\n"
        )
        after = before.replace("run(self: object)", "run(self)")
        findings = review_diff("demo", "pkg/api.py", before, after, [rule])
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 6)

    def test_history_keeps_duplicate_entity_names(self) -> None:
        source = (
            "class First:\n"
            "    def run(self):\n"
            "        return 1\n\n"
            "class Second:\n"
            "    def run(self):\n"
            "        return 2\n"
        )
        groups = _transaction_groups(analyze_source("demo", "pkg/api.py", source))
        self.assertEqual(len(groups[("function", "run")]), 2)

    def test_snapshot_marker_does_not_hide_archive_root(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive_root = root / "repository-commit"
            archive_root.mkdir()
            (root / ".complete").write_text("commit", encoding="utf-8")
            self.assertEqual(find_repository_root(root), archive_root)

    def test_reviewer_normalizes_repository_path(self) -> None:
        rule = make_rule()
        findings = review_source(
            "demo",
            "pkg\\api.py",
            "def endpoint(value):\n    return value\n",
            [rule],
        )
        self.assertEqual(findings[0].path, "pkg/api.py")

    def test_demo_examples_are_interleaved_by_repository(self) -> None:
        examples = [
            {"repository_id": "alpha", "source": "a1"},
            {"repository_id": "alpha", "source": "a2"},
            {"repository_id": "beta", "source": "b1"},
            {"repository_id": "beta", "source": "b2"},
        ]
        selected = select_demo_examples(examples, limit=4)
        self.assertEqual(
            [item["source"] for item in selected],
            ["a1", "b1", "a2", "b2"],
        )

    def test_missing_expected_requires_two_observed_anomalies(self) -> None:
        spec = RepositorySpec("demo", "owner/demo", "0" * 40)
        rule = make_rule()
        one_anomaly = [
            make_transaction(set(), path="pkg/a.py"),
            make_transaction({"annotation"}, path="pkg/b.py"),
        ]
        patterns, _ = mine_bad_patterns(
            [spec], [rule], {"demo": one_anomaly}, {"demo": []}, []
        )
        self.assertEqual(patterns, [])
        two_anomalies = one_anomaly + [make_transaction(set(), path="pkg/c.py")]
        patterns, _ = mine_bad_patterns(
            [spec], [rule], {"demo": two_anomalies}, {"demo": []}, []
        )
        self.assertEqual(len(patterns), 1)
        self.assertEqual(patterns[0].pattern_type, "missing_expected")

    def test_historically_removed_pattern_meets_quality_thresholds(self) -> None:
        spec = RepositorySpec("demo", "owner/demo", "0" * 40)
        events = [
            make_history_event("removed", commit=str(index) * 40)
            for index in range(1, 4)
        ]
        patterns, diagnostics = mine_bad_patterns(
            [spec], [], {"demo": []}, {"demo": []}, events
        )
        self.assertEqual(len(patterns), 1)
        self.assertEqual(patterns[0].pattern_type, "historically_removed")
        self.assertEqual(patterns[0].suggested_action, "remove_present")
        self.assertEqual(diagnostics["historically_removed_count"], 1)

    def test_historical_bad_pattern_conflicting_with_good_rule_is_rejected(self) -> None:
        spec = RepositorySpec("demo", "owner/demo", "0" * 40)
        good_rule = make_rule(
            consequent="call:legacy_api",
            category="call",
        )
        events = [
            make_history_event("removed", commit=str(index) * 40)
            for index in range(1, 4)
        ]
        patterns, diagnostics = mine_bad_patterns(
            [spec], [good_rule], {"demo": []}, {"demo": []}, events
        )
        historical = [
            pattern
            for pattern in patterns
            if pattern.pattern_type == "historically_removed"
        ]
        self.assertEqual(historical, [])
        self.assertEqual(
            diagnostics["history_groups_rejected_as_good_rule_conflicts"], 1
        )

    def test_bad_pattern_match_respects_suggested_action(self) -> None:
        missing = make_bad_pattern()
        self.assertTrue(bad_pattern_matches(missing, make_transaction(set())))
        self.assertFalse(
            bad_pattern_matches(missing, make_transaction({"annotation"}))
        )
        present = make_bad_pattern(
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        self.assertTrue(
            bad_pattern_matches(present, make_transaction({"call:legacy_api"}))
        )
        self.assertFalse(bad_pattern_matches(present, make_transaction(set())))

    def test_bad_pattern_evaluation_uses_held_out_snapshot_and_history(self) -> None:
        missing = make_bad_pattern()
        removed = make_bad_pattern(
            pattern_id="CRG-B002",
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        transactions = {
            "demo": [
                make_transaction(set(), path="pkg/a.py"),
                make_transaction(
                    {"annotation", "call:legacy_api"}, path="pkg/b.py"
                ),
            ]
        }
        history_events = [
            make_history_event("removed", split="test"),
            make_history_event("added", split="test", commit="2" * 40),
            make_history_event("removed", split="test", commit="3" * 40),
        ]
        history_evaluation = {
            "cases": [
                {"rule_id": "CRG-T01", "pair_success": True},
                {"rule_id": "CRG-T01", "pair_success": False},
            ]
        }
        result = evaluate_bad_patterns(
            [missing, removed], transactions, history_events, history_evaluation
        )
        self.assertEqual(result["summary"]["test_context_count"], 4)
        self.assertEqual(result["summary"]["test_recurrence_count"], 2)
        self.assertEqual(result["summary"]["test_recurrence_rate"], 0.5)
        self.assertEqual(
            result["summary"]["historically_removed_test_direction_consistency"],
            0.666667,
        )
        self.assertEqual(
            result["summary"]["missing_expected_successful_history_cases"], 1
        )

    def test_bad_pattern_json_round_trip(self) -> None:
        pattern = make_bad_pattern(requires=["call:factory"])
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            write_bad_patterns(output, [pattern])
            loaded = load_bad_patterns(output / "bad_patterns.json")
            raw = json.loads(
                (output / "bad_patterns.json").read_text(encoding="utf-8")
            )
        self.assertEqual(loaded, [pattern])
        self.assertEqual(raw[0]["requires"], ["call:factory"])

    def test_bad_pattern_reviewer_reports_historical_removal(self) -> None:
        pattern = make_bad_pattern(
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        source = "def build_value():\n    return legacy_api()\n"
        findings = review_bad_patterns(
            "demo", "pkg/example.py", source, [pattern]
        )
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].pattern_id, "CRG-B001")
        self.assertEqual(findings[0].line, 2)
        self.assertEqual(findings[0].entity_line, 1)

    def test_repair_target_collection_covers_rules_and_bad_patterns(self) -> None:
        rule = make_rule()
        pattern = make_bad_pattern(
            pattern_id="CRG-B002",
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        source = "def build_value(value):\n    return legacy_api(value)\n"
        targets = collect_repair_targets(
            "demo", "pkg/example.py", source, [rule], [pattern]
        )
        self.assertEqual(
            [target.target_id for target in targets],
            ["CRG-T01", "CRG-B002"],
        )
        selected = select_repair_target(targets, "CRG-B002", line=1)
        self.assertEqual(selected.suggested_action, "remove_present")

    def test_validated_repair_resolves_target_without_new_findings(self) -> None:
        rule = make_rule()
        source = "def build_value(value):\n    return value\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [rule], []
        )[0]
        client = FakeRepairClient(
            "def build_value(value: object) -> object:\n    return value"
        )
        proposal = generate_llm_repair(source, target, [rule], [], client)
        self.assertEqual(proposal.status, "validated")
        self.assertTrue(proposal.syntax_valid)
        self.assertTrue(proposal.context_preserved)
        self.assertTrue(proposal.target_resolved)
        self.assertEqual(proposal.new_issue_count, 0)
        self.assertIn("value: object", proposal.replacement_source or "")

    def test_repair_normalizes_literal_escaped_newlines(self) -> None:
        rule = make_rule()
        source = "def build_value(value):\n    return value\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [rule], []
        )[0]
        escaped = "def build_value(value: object) -> object:\\n    return value"
        proposal = generate_llm_repair(
            source,
            target,
            [rule],
            [],
            FakeRepairClient(escaped),
        )
        self.assertEqual(proposal.status, "validated")
        self.assertIn("object) -> object:\n", proposal.replacement_source or "")

    def test_local_edit_protocol_repairs_crg050_shape(self) -> None:
        rule = make_rule(
            rule_id="CRG-050",
            repository_id="pytest",
            scope="testing",
            requires=["call:result.stdout.fnmatch_lines"],
            consequent="call:pytester.runpytest",
            category="call",
        )
        source = (
            "def test_importerror(pytester):\n"
            "    result = __removed_rule_call__()\n"
            "    result.stdout.fnmatch_lines('error')\n"
        )
        target = collect_repair_targets(
            "pytest", "testing/test_monkeypatch.py", source, [rule], []
        )[0]

        class EditClient:
            model = "fake-edit-model"
            context_window_tokens = 8192
            max_tokens = 1800

            def propose(self, target: object, snippet: str) -> RepairCandidate:
                return RepairCandidate(
                    replacement_code=None,
                    edits=[
                        RepairEdit(
                            "result = __removed_rule_call__()",
                            "result = pytester.runpytest()",
                        )
                    ],
                    explanation="Restore the missing pytester call.",
                )

        proposal = generate_llm_repair(source, target, [rule], [], EditClient())
        self.assertEqual(proposal.status, "validated")
        self.assertEqual(proposal.repair_mode, "edits")
        self.assertTrue(proposal.target_resolved)
        self.assertIn("pytester.runpytest()", proposal.replacement_source or "")

        class PartialCallEditClient(EditClient):
            def propose(self, target: object, snippet: str) -> RepairCandidate:
                return RepairCandidate(
                    replacement_code=None,
                    edits=[
                        RepairEdit(
                            "__removed_rule_call__",
                            "pytester.runpytest()",
                        )
                    ],
                    explanation="Restore the missing pytester call.",
                )

        normalized = generate_llm_repair(
            source,
            target,
            [rule],
            [],
            PartialCallEditClient(),
        )
        self.assertEqual(normalized.status, "validated")
        self.assertEqual(normalized.repair_mode, "edits+call_normalization")
        self.assertNotIn("runpytest()()", normalized.replacement_source or "")

    def test_repair_rejects_deleting_rule_context(self) -> None:
        rule = make_rule(requires=["call:factory"])
        source = "def build_value(value):\n    return factory(value)\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [rule], []
        )[0]
        client = FakeRepairClient(
            "def build_value(value: object) -> object:\n    return value"
        )
        proposal = generate_llm_repair(source, target, [rule], [], client)
        self.assertEqual(proposal.status, "rejected")
        self.assertFalse(proposal.context_preserved)
        self.assertIsNone(proposal.replacement_source)
        self.assertTrue(
            any("target context" in error for error in proposal.validation_errors)
        )

    def test_repair_rejects_new_cascading_finding(self) -> None:
        annotation_rule = make_rule()
        async_rule = make_rule(
            rule_id="CRG-T02",
            requires=["annotation"],
            consequent="async",
            category="async",
        )
        source = "def build_value(value):\n    return value\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [annotation_rule, async_rule], []
        )[0]
        client = FakeRepairClient(
            "def build_value(value: object) -> object:\n    return value"
        )
        proposal = generate_llm_repair(
            source,
            target,
            [annotation_rule, async_rule],
            [],
            client,
        )
        self.assertEqual(proposal.status, "rejected")
        self.assertEqual(proposal.new_issue_count, 1)
        self.assertTrue(
            any("new finding" in error for error in proposal.validation_errors)
        )

    def test_validated_repair_removes_historical_bad_pattern(self) -> None:
        pattern = make_bad_pattern(
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        source = "def build_value():\n    legacy_api()\n    return 1\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [], [pattern]
        )[0]
        client = FakeRepairClient("def build_value():\n    return 1")
        proposal = generate_llm_repair(source, target, [], [pattern], client)
        self.assertEqual(proposal.status, "validated")
        self.assertTrue(proposal.context_preserved)
        self.assertTrue(proposal.target_resolved)
        self.assertNotIn("legacy_api", proposal.replacement_source or "")

    def test_repair_rejects_oversized_replacement(self) -> None:
        rule = make_rule()
        source = "def build_value(value):\n    return value\n"
        target = collect_repair_targets(
            "demo", "pkg/example.py", source, [rule], []
        )[0]
        replacement = (
            "def build_value(value: object) -> object:\n"
            f"    description = {('x' * 600)!r}\n"
            "    return value"
        )
        proposal = generate_llm_repair(
            source,
            target,
            [rule],
            [],
            FakeRepairClient(replacement),
        )
        self.assertEqual(proposal.status, "rejected")
        self.assertIsNone(proposal.replacement_source)
        self.assertTrue(
            any("characters; limit" in error for error in proposal.validation_errors)
        )

    def test_deterministic_ast_repair_restores_common_structural_features(self) -> None:
        cases = [
            (
                "function",
                "def build(value):\n    return value\n",
                make_rule(consequent="annotation", category="annotation"),
                "object",
            ),
            (
                "function",
                "def build():\n    return 1\n",
                make_rule(consequent="async", category="async"),
                "async def build",
            ),
            (
                "function",
                "def build():\n    return 1\n",
                make_rule(consequent="decorator:cached", category="decorator"),
                "@cached",
            ),
            (
                "class",
                "class Model:\n    pass\n",
                make_rule(
                    entity_kind="class",
                    consequent="base:BaseModel",
                    category="base",
                ),
                "class Model(BaseModel)",
            ),
            (
                "function",
                "def build():\n    __removed_rule_call__()\n    return 1\n",
                make_rule(consequent="call:factory", category="call"),
                "factory()",
            ),
        ]
        for kind, source, rule, expected in cases:
            target = collect_repair_targets("demo", "pkg/example.py", source, [rule], [])[0]
            proposal = generate_llm_repair(
                source,
                target,
                [rule],
                [],
                DeterministicRepairClient(),
            )
            self.assertEqual(proposal.status, "validated", kind)
            self.assertIn(expected, proposal.replacement_source or "", kind)
            self.assertEqual(proposal.provider, "deterministic_ast")

    def test_deterministic_ast_repair_refuses_to_guess_missing_call(self) -> None:
        rule = make_rule(consequent="call:factory", category="call")
        source = "def build(value):\n    return value\n"
        target = collect_repair_targets("demo", "pkg/example.py", source, [rule], [])[0]
        proposal = generate_llm_repair(
            source,
            target,
            [rule],
            [],
            DeterministicRepairClient(),
        )
        self.assertEqual(proposal.status, "rejected")
        self.assertTrue(
            any("cannot infer arguments" in error for error in proposal.validation_errors)
        )

    def test_deterministic_ast_repair_removes_standalone_bad_call(self) -> None:
        pattern = make_bad_pattern(
            pattern_type="historically_removed",
            feature="call:legacy_api",
            category="call",
            source_rule_id=None,
            suggested_action="remove_present",
        )
        source = "def build_value():\n    legacy_api()\n    return 1\n"
        target = collect_repair_targets("demo", "pkg/example.py", source, [], [pattern])[0]
        proposal = generate_llm_repair(
            source,
            target,
            [],
            [pattern],
            DeterministicRepairClient(),
        )
        self.assertEqual(proposal.status, "validated")
        self.assertNotIn("legacy_api", proposal.replacement_source or "")


if __name__ == "__main__":
    unittest.main()
