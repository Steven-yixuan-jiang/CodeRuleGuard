#!/usr/bin/env python3
from __future__ import annotations

import argparse
import platform
import sys
import time
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.ast_features import analyze_repository
from coderuleguard.bad_patterns import mine_bad_patterns
from coderuleguard.data import load_repository_specs, snapshot_path
from coderuleguard.evaluation import (
    evaluate_bad_patterns,
    evaluate_history_corrections,
    evaluate_synthetic_mutations,
)
from coderuleguard.history import mine_history_events
from coderuleguard.miner import (
    ablation_summary,
    attach_history,
    attach_project_specificity,
    mine_candidate_rules,
    prune_redundant_rules,
    quality_filter_rules,
    select_rules,
    split_transactions,
)
from coderuleguard.output import (
    write_bad_patterns,
    write_json,
    write_metrics_csv,
    write_rules,
)


def main() -> None:
    if sys.version_info < (3, 12):
        raise SystemExit("Python 3.12 or newer is required for the pinned repositories.")
    parser = argparse.ArgumentParser(description="Run CodeRuleGuard mining and evaluation pipeline.")
    parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "config/repositories.json")
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--history-root", type=Path)
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "results")
    parser.add_argument("--rules-per-repository", type=int, default=12)
    parser.add_argument("--min-validation-applicable", type=int, default=3)
    parser.add_argument("--min-wilson-lower-bound", type=float, default=0.4)
    parser.add_argument("--project-specificity-weight", type=float, default=0.05)
    parser.add_argument("--dominance-tolerance", type=float, default=0.02)
    parser.add_argument("--min-bad-pattern-occurrences", type=int, default=2)
    parser.add_argument("--min-history-removals", type=int, default=3)
    parser.add_argument("--min-history-removal-confidence", type=float, default=0.75)
    parser.add_argument("--min-history-removal-wilson", type=float, default=0.3)
    parser.add_argument("--skip-history", action="store_true")
    args = parser.parse_args()
    if not args.skip_history and args.history_root is None:
        parser.error("--history-root is required unless --skip-history is used")
    if args.rules_per_repository <= 0:
        parser.error("--rules-per-repository must be positive")
    if args.min_validation_applicable <= 0:
        parser.error("--min-validation-applicable must be positive")
    if not 0.0 <= args.min_wilson_lower_bound <= 1.0:
        parser.error("--min-wilson-lower-bound must be between 0 and 1")
    if not 0.0 <= args.project_specificity_weight <= 0.5:
        parser.error("--project-specificity-weight must be between 0 and 0.5")
    if not 0.0 <= args.dominance_tolerance <= 1.0:
        parser.error("--dominance-tolerance must be between 0 and 1")
    if args.min_bad_pattern_occurrences <= 0:
        parser.error("--min-bad-pattern-occurrences must be positive")
    if args.min_history_removals <= 0:
        parser.error("--min-history-removals must be positive")
    if not 0.0 <= args.min_history_removal_confidence <= 1.0:
        parser.error("--min-history-removal-confidence must be between 0 and 1")
    if not 0.0 <= args.min_history_removal_wilson <= 1.0:
        parser.error("--min-history-removal-wilson must be between 0 and 1")

    started = time.perf_counter()
    specs = load_repository_specs(args.config)
    all_candidates = []
    train_by_repository = {}
    validation_by_repository = {}
    test_by_repository = {}
    source_roots = {}
    repository_summaries = []
    for spec in specs:
        root = snapshot_path(args.source_root, spec.id)
        source_roots[spec.id] = root
        transactions, failures = analyze_repository(spec.id, root)
        train, validation, test = split_transactions(transactions)
        train_by_repository[spec.id] = train
        validation_by_repository[spec.id] = validation
        test_by_repository[spec.id] = test
        candidates = mine_candidate_rules(spec, train, validation)
        all_candidates.extend(candidates)
        repository_summaries.append(
            {
                "id": spec.id,
                "repository": spec.repository,
                "commit": spec.commit,
                "parsed_files": len({item.path for item in transactions}),
                "transaction_count": len(transactions),
                "train_files": len({item.path for item in train}),
                "validation_files": len({item.path for item in validation}),
                "test_files": len({item.path for item in test}),
                "parse_failures": failures,
                "candidate_rule_count": len(candidates),
            }
        )
        print(
            f"{spec.id}: files={repository_summaries[-1]['parsed_files']} "
            f"transactions={len(transactions)} candidates={len(candidates)}"
        )

    history_events = []
    history_summaries = []
    history_roots = {}
    if not args.skip_history:
        assert args.history_root is not None
        for spec in specs:
            if not spec.history_enabled:
                continue
            repository = args.history_root / spec.id
            if not (repository / ".git").exists():
                raise FileNotFoundError(f"missing history repository: {repository}")
            events, summary = mine_history_events(spec, repository)
            history_events.extend(events)
            history_summaries.append(summary)
            history_roots[spec.id] = repository
            print(f"{spec.id} history: commits={summary['parsed_commits']} events={len(events)}")

    attach_history(all_candidates, history_events)
    attach_project_specificity(
        all_candidates,
        train_by_repository,
        specificity_weight=args.project_specificity_weight,
    )
    quality_candidates = quality_filter_rules(
        all_candidates,
        min_validation_applicable=args.min_validation_applicable,
        min_wilson_lower_bound=args.min_wilson_lower_bound,
    )
    prepared_candidates, pruning_diagnostics = prune_redundant_rules(
        quality_candidates,
        dominance_tolerance=args.dominance_tolerance,
    )
    selected = select_rules(
        prepared_candidates,
        per_repository=args.rules_per_repository,
        prepared=True,
    )
    write_rules(args.output, selected)
    write_json(args.output / "history_events.json", [event.to_dict() for event in history_events])

    ablation = ablation_summary(
        all_candidates,
        quality_candidates=quality_candidates,
        prepared_candidates=prepared_candidates,
    )
    write_json(args.output / "ablation.json", ablation)
    write_metrics_csv(args.output / "ablation.csv", ablation)

    synthetic = evaluate_synthetic_mutations(selected, test_by_repository, source_roots)
    write_json(args.output / "synthetic_evaluation.json", synthetic)
    write_metrics_csv(args.output / "synthetic_per_rule.csv", synthetic["per_rule"])

    history_evaluation = evaluate_history_corrections(
        selected,
        history_events,
        history_roots,
    )
    write_json(args.output / "history_evaluation.json", history_evaluation)

    bad_patterns, bad_pattern_diagnostics = mine_bad_patterns(
        specs,
        selected,
        train_by_repository,
        validation_by_repository,
        history_events,
        minimum_snapshot_occurrences=args.min_bad_pattern_occurrences,
        minimum_history_corrections=args.min_history_removals,
        minimum_history_correction_confidence=(
            args.min_history_removal_confidence
        ),
        minimum_history_wilson_lower_bound=args.min_history_removal_wilson,
    )
    write_bad_patterns(args.output, bad_patterns)
    bad_pattern_evaluation = evaluate_bad_patterns(
        bad_patterns,
        test_by_repository,
        history_events,
        history_evaluation,
    )
    write_json(
        args.output / "bad_pattern_evaluation.json",
        bad_pattern_evaluation,
    )

    elapsed = time.perf_counter() - started
    summary = {
        "topic": "Mining Project-Specific Coding Rules for Automated Code Review",
        "python_version": platform.python_version(),
        "repository_count": len(specs),
        "repositories": repository_summaries,
        "candidate_rule_count": len(all_candidates),
        "quality_candidate_rule_count": len(quality_candidates),
        "deduplicated_candidate_rule_count": len(prepared_candidates),
        "quality_thresholds": {
            "min_train_confidence": 0.75,
            "min_validation_confidence": 0.75,
            "min_validation_applicable": args.min_validation_applicable,
            "min_wilson_lower_bound": args.min_wilson_lower_bound,
            "project_specificity_weight": args.project_specificity_weight,
            "dominance_tolerance": args.dominance_tolerance,
        },
        "pruning": pruning_diagnostics,
        "selected_rule_count": len(selected),
        "selected_rules_by_repository": dict(Counter(rule.repository_id for rule in selected)),
        "selected_rules_by_category": dict(Counter(rule.category for rule in selected)),
        "history": history_summaries,
        "synthetic_evaluation": synthetic["summary"],
        "history_evaluation": history_evaluation["summary"],
        "bad_pattern_mining": bad_pattern_diagnostics,
        "bad_pattern_count": len(bad_patterns),
        "bad_patterns_by_type": dict(
            Counter(pattern.pattern_type for pattern in bad_patterns)
        ),
        "bad_patterns_by_repository": dict(
            Counter(pattern.repository_id for pattern in bad_patterns)
        ),
        "bad_pattern_evaluation": bad_pattern_evaluation["summary"],
        "elapsed_seconds": round(elapsed, 3),
    }
    write_json(args.output / "summary.json", summary)
    print(
        f"completed: candidates={len(all_candidates)} quality={len(quality_candidates)} "
        f"deduplicated={len(prepared_candidates)} selected={len(selected)} "
        f"bad_patterns={len(bad_patterns)} f1={synthetic['summary']['f1']} "
        f"elapsed={elapsed:.1f}s"
    )


if __name__ == "__main__":
    main()
