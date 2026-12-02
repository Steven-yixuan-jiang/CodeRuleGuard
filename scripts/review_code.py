#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.reviewer import load_rules, review_diff, review_source


def main() -> None:
    parser = argparse.ArgumentParser(description="Review a Python file or a before/after change.")
    parser.add_argument("--repository", required=True, help="repository id such as flask or httpx")
    parser.add_argument("--path", required=True, help="repository-relative path used for rule scope")
    parser.add_argument("--file", type=Path, required=True, help="local Python source file")
    parser.add_argument(
        "--before",
        type=Path,
        help="optional previous version; when supplied, report only newly introduced findings",
    )
    parser.add_argument("--rules", type=Path, default=PROJECT_ROOT / "results/rules.json")
    args = parser.parse_args()
    rules = load_rules(args.rules)
    source = args.file.read_text(encoding="utf-8", errors="ignore")
    if args.before:
        before = args.before.read_text(encoding="utf-8", errors="ignore")
        findings = review_diff(args.repository, args.path, before, source, rules)
    else:
        findings = review_source(args.repository, args.path, source, rules)
    print(json.dumps([item.to_dict() for item in findings], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
