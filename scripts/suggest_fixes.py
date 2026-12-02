#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.bad_patterns import load_bad_patterns
from coderuleguard.repairs import (
    DEFAULT_CONTEXT_WINDOW_TOKENS,
    DEFAULT_MAX_CONTEXT_CHARACTERS,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DeterministicRepairClient,
    OpenAICompatibleRepairClient,
    collect_repair_targets,
    generate_llm_repair,
    select_repair_target,
)
from coderuleguard.reviewer import load_rules


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "List repair advice or generate a locally validated candidate patch."
        )
    )
    parser.add_argument("--repository", required=True)
    parser.add_argument("--path", required=True, help="repository-relative path")
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--rules", type=Path, default=PROJECT_ROOT / "results/rules.json")
    parser.add_argument(
        "--bad-patterns",
        type=Path,
        default=PROJECT_ROOT / "results/bad_patterns.json",
    )
    parser.add_argument(
        "--provider",
        choices=("advisory", "deterministic", "qwen"),
        default="advisory",
    )
    parser.add_argument("--target", help="rule or bad-pattern id to repair")
    parser.add_argument("--line", type=int, help="disambiguate repeated target ids")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("QWEN_BASE_URL", ""),
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("QWEN_MODEL", "qwen3-8b-sat"),
    )
    parser.add_argument(
        "--api-key-env",
        default="QWEN_API_KEY",
        help="environment variable containing the API key",
    )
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
    parser.add_argument(
        "--apply-output",
        type=Path,
        help="write a validated replacement to a new path; never overwrites --file",
    )
    args = parser.parse_args()
    if args.apply_output and args.apply_output.resolve() == args.file.resolve():
        parser.error("--apply-output must differ from --file")
    if args.context_tokens <= 0 or args.max_output_tokens <= 0:
        parser.error("--context-tokens and --max-output-tokens must be positive")
    if args.max_context_chars <= 0:
        parser.error("--max-context-chars must be positive")

    source = args.file.read_text(encoding="utf-8", errors="ignore")
    rules = load_rules(args.rules)
    patterns = load_bad_patterns(args.bad_patterns)
    targets = collect_repair_targets(
        args.repository,
        args.path,
        source,
        rules,
        patterns,
    )
    if args.provider == "advisory":
        selected = targets
        if args.target:
            selected = [select_repair_target(targets, args.target, args.line)]
        print(
            json.dumps(
                {
                    "provider": "advisory",
                    "target_count": len(selected),
                    "targets": [target.to_dict() for target in selected],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    if not args.target:
        parser.error("--target is required with a repair provider")
    if args.provider == "deterministic":
        client = DeterministicRepairClient()
    else:
        if not args.base_url:
            parser.error("--base-url or QWEN_BASE_URL is required")
        api_key = os.environ.get(args.api_key_env, "")
        if not api_key:
            parser.error(f"environment variable {args.api_key_env} is empty")
        client = OpenAICompatibleRepairClient(
            args.base_url,
            api_key,
            args.model,
            timeout=args.timeout,
            max_tokens=args.max_output_tokens,
            context_window_tokens=args.context_tokens,
        )
    target = select_repair_target(targets, args.target, args.line)
    proposal = generate_llm_repair(
        source,
        target,
        rules,
        patterns,
        client,
        maximum_context_characters=args.max_context_chars,
    )
    if args.apply_output:
        if proposal.status != "validated" or proposal.replacement_source is None:
            parser.error("only a validated proposal can be written")
        args.apply_output.parent.mkdir(parents=True, exist_ok=True)
        args.apply_output.write_text(proposal.replacement_source, encoding="utf-8")
    print(json.dumps(proposal.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
