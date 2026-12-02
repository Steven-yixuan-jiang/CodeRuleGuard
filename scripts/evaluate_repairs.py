#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.bad_patterns import load_bad_patterns
from coderuleguard.output import write_json
from coderuleguard.repairs import (
    DEFAULT_CONTEXT_WINDOW_TOKENS,
    DEFAULT_MAX_CONTEXT_CHARACTERS,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DeterministicRepairClient,
    OpenAICompatibleRepairClient,
    collect_repair_targets,
    generate_llm_repair,
)
from coderuleguard.reviewer import load_rules


def _selected_examples(
    examples: list[dict[str, object]],
    limit: int,
) -> list[dict[str, object]]:
    selected: list[dict[str, object]] = []
    seen_repositories: set[str] = set()
    for example in examples:
        repository_id = str(example["repository_id"])
        if repository_id in seen_repositories:
            continue
        selected.append(example)
        seen_repositories.add(repository_id)
        if len(selected) >= limit:
            break
    if len(selected) < limit:
        selected_ids = {id(example) for example in selected}
        selected.extend(
            example
            for example in examples
            if id(example) not in selected_ids
        )
    return selected[:limit]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate deterministic or Qwen repair generation on fixed synthetic violations."
    )
    parser.add_argument(
        "--results", type=Path, default=PROJECT_ROOT / "results"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "results/qwen_repair_evaluation.json",
    )
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument(
        "--provider",
        choices=("qwen", "deterministic"),
        default=os.environ.get("REPAIR_PROVIDER", "qwen"),
        help="repair candidate provider used by the fixed evaluation",
    )
    parser.add_argument(
        "--base-url", default=os.environ.get("QWEN_BASE_URL", "")
    )
    parser.add_argument(
        "--model", default=os.environ.get("QWEN_MODEL", "qwen3-8b-sat")
    )
    parser.add_argument("--api-key-env", default="QWEN_API_KEY")
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument(
        "--context-tokens",
        type=int,
        default=int(os.environ.get("QWEN_CONTEXT_TOKENS", DEFAULT_CONTEXT_WINDOW_TOKENS)),
        help="total model context window, including prompt and completion",
    )
    parser.add_argument(
        "--max-output-tokens",
        type=int,
        default=int(os.environ.get("QWEN_MAX_OUTPUT_TOKENS", DEFAULT_MAX_OUTPUT_TOKENS)),
        help="maximum completion tokens reserved for the repair JSON",
    )
    parser.add_argument(
        "--max-context-chars",
        type=int,
        default=int(
            os.environ.get(
                "QWEN_MAX_CONTEXT_CHARS",
                DEFAULT_MAX_CONTEXT_CHARACTERS,
            )
        ),
        help="maximum source characters sent for one repair target",
    )
    args = parser.parse_args()
    if args.limit <= 0:
        parser.error("--limit must be positive")
    api_key = ""
    if args.provider == "qwen":
        if not args.base_url:
            parser.error("--base-url or QWEN_BASE_URL is required")
        api_key = os.environ.get(args.api_key_env, "")
        if not api_key:
            parser.error(f"environment variable {args.api_key_env} is empty")
    if args.context_tokens <= 0 or args.max_output_tokens <= 0:
        parser.error("--context-tokens and --max-output-tokens must be positive")
    if args.max_context_chars <= 0:
        parser.error("--max-context-chars must be positive")

    rules = load_rules(args.results / "rules.json")
    patterns = load_bad_patterns(args.results / "bad_patterns.json")
    synthetic = json.loads(
        (args.results / "synthetic_evaluation.json").read_text(encoding="utf-8")
    )
    if args.provider == "deterministic":
        client = DeterministicRepairClient()
    else:
        client = OpenAICompatibleRepairClient(
            args.base_url,
            api_key,
            args.model,
            timeout=args.timeout,
            max_tokens=args.max_output_tokens,
            context_window_tokens=args.context_tokens,
        )
    cases: list[dict[str, object]] = []
    started = time.perf_counter()
    for example in _selected_examples(synthetic.get("examples", []), args.limit):
        repository_id = str(example["repository_id"])
        path = str(example["path"])
        source = str(example["source"])
        target_id = str(example["rule_id"])
        entity = str(example["entity"])
        targets = [
            target
            for target in collect_repair_targets(
                repository_id,
                path,
                source,
                rules,
                patterns,
            )
            if target.target_id == target_id and target.entity_name == entity
        ]
        case: dict[str, object] = {
            "target_id": target_id,
            "repository_id": repository_id,
            "path": path,
            "entity": entity,
            "source": "fixed synthetic mutation",
        }
        try:
            if not targets:
                raise ValueError("synthetic target was not found")
            proposal = generate_llm_repair(
                source,
                targets[0],
                rules,
                patterns,
                client,
                maximum_context_characters=args.max_context_chars,
            )
            proposal_value = proposal.to_dict()
            proposal_value.pop("replacement_source", None)
            case.update(proposal_value)
        except (RuntimeError, ValueError, SyntaxError) as error:
            case.update(
                {
                    "status": "error",
                    "validation_errors": [str(error)],
                }
            )
        cases.append(case)

    historical_pattern = next(
        (
            pattern
            for pattern in patterns
            if pattern.pattern_type == "historically_removed"
            and pattern.feature == "call:rv.close"
        ),
        None,
    )
    if historical_pattern is not None:
        source = (
            "def test_response(client):\n"
            "    rv = client.get('/')\n"
            "    rv.close()\n"
            "    return rv.status_code\n"
        )
        targets = [
            target
            for target in collect_repair_targets(
                historical_pattern.repository_id,
                "tests/example.py",
                source,
                rules,
                patterns,
            )
            if target.target_id == historical_pattern.pattern_id
        ]
        case = {
            "target_id": historical_pattern.pattern_id,
            "repository_id": historical_pattern.repository_id,
            "path": "tests/example.py",
            "entity": "test_response",
            "source": "fixed historical-removal fixture",
        }
        try:
            if not targets:
                raise ValueError("historical-removal target was not found")
            proposal = generate_llm_repair(
                source,
                targets[0],
                rules,
                patterns,
                client,
                maximum_context_characters=args.max_context_chars,
            )
            proposal_value = proposal.to_dict()
            proposal_value.pop("replacement_source", None)
            case.update(proposal_value)
        except (RuntimeError, ValueError, SyntaxError) as error:
            case.update(
                {
                    "status": "error",
                    "validation_errors": [str(error)],
                }
            )
        cases.append(case)

    validated = sum(case.get("status") == "validated" for case in cases)
    rejected = sum(case.get("status") == "rejected" for case in cases)
    errors = sum(case.get("status") == "error" for case in cases)
    result = {
        "provider": args.provider if args.provider == "deterministic" else "openai_compatible",
        "model": client.model,
        "maximum_context_tokens": args.context_tokens,
        "max_output_tokens": args.max_output_tokens,
        "maximum_context_characters": args.max_context_chars,
        "repair_protocol": (
            "deterministic_ast_with_validated_full_replacement"
            if args.provider == "deterministic"
            else "exact_anchor_edits_preferred_with_full_replacement_fallback"
        ),
        "selection": "one fixed synthetic example per repository plus one reverse-pattern fixture",
        "summary": {
            "case_count": len(cases),
            "validated": validated,
            "rejected": rejected,
            "errors": errors,
            "validation_rate": round(validated / len(cases), 6) if cases else None,
            "elapsed_seconds": round(time.perf_counter() - started, 3),
        },
        "cases": cases,
    }
    write_json(args.output, result)
    print(json.dumps(result["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
