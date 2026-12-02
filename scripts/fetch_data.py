#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from coderuleguard.data import download_snapshot, fetch_history, load_repository_specs


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch pinned snapshots and selected repository histories.")
    parser.add_argument("--config", type=Path, default=PROJECT_ROOT / "config/repositories.json")
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--history-root", type=Path)
    parser.add_argument("--snapshots", action="store_true", help="download source snapshots")
    parser.add_argument("--histories", action="store_true", help="fetch fixed commit histories")
    args = parser.parse_args()
    if not args.snapshots and not args.histories:
        args.snapshots = args.histories = True
    if args.snapshots and args.source_root is None:
        parser.error("--source-root is required when fetching snapshots")
    if args.histories and args.history_root is None:
        parser.error("--history-root is required when fetching histories")
    specs = load_repository_specs(args.config)
    for spec in specs:
        if args.snapshots:
            assert args.source_root is not None
            path = download_snapshot(spec, args.source_root)
            print(f"snapshot {spec.id}: {path}")
        if args.histories and spec.history_enabled:
            assert args.history_root is not None
            path = fetch_history(spec, args.history_root)
            print(f"history {spec.id}: {path}")


if __name__ == "__main__":
    main()
