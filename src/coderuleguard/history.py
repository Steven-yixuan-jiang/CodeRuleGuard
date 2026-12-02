from __future__ import annotations

import subprocess
import hashlib
from collections import defaultdict
from pathlib import Path

from .ast_features import analyze_source
from .models import FeatureTransaction, HistoryEvent, RepositorySpec


def _git(repo: Path, *arguments: str, allow_failure: bool = False) -> str | None:
    result = subprocess.run(
        ["git", *arguments],
        cwd=repo,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode and not allow_failure:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    if result.returncode:
        return None
    return result.stdout


def _show(repo: Path, revision: str, path: str) -> str | None:
    return _git(repo, "show", f"{revision}:{path}", allow_failure=True)


def _transaction_groups(
    transactions: list[FeatureTransaction],
) -> dict[tuple[str, str], list[FeatureTransaction]]:
    values: dict[tuple[str, str], list[FeatureTransaction]] = defaultdict(list)
    for transaction in transactions:
        values[(transaction.kind, transaction.name)].append(transaction)
    for group in values.values():
        group.sort(key=lambda transaction: transaction.lineno)
    return values


def mine_history_events(
    spec: RepositorySpec,
    repository: Path,
    max_changed_files: int = 30,
) -> tuple[list[HistoryEvent], dict[str, object]]:
    output = _git(
        repository,
        "rev-list",
        "--first-parent",
        "--max-count",
        str(spec.history_commits),
        spec.commit,
    )
    commits = list(reversed([line for line in (output or "").splitlines() if line]))
    events: list[HistoryEvent] = []
    parsed_commits = 0
    skipped_commits = 0
    parse_failures = 0
    changed_files_total = 0
    for commit in commits:
        parent_output = _git(repository, "rev-parse", f"{commit}^", allow_failure=True)
        if not parent_output:
            continue
        parent = parent_output.strip()
        names_output = _git(
            repository,
            "diff",
            "--name-only",
            "--diff-filter=M",
            parent,
            commit,
            "--",
            "*.py",
        )
        paths = [path for path in (names_output or "").splitlines() if path]
        if len(paths) > max_changed_files:
            skipped_commits += 1
            continue
        split = (
            "test"
            if hashlib.sha256(commit.encode("utf-8")).digest()[0] < 51
            else "train"
        )
        parsed_commits += 1
        changed_files_total += len(paths)
        for path in paths:
            before = _show(repository, parent, path)
            after = _show(repository, commit, path)
            if before is None or after is None:
                continue
            try:
                before_groups = _transaction_groups(analyze_source(spec.id, path, before))
                after_groups = _transaction_groups(analyze_source(spec.id, path, after))
            except (SyntaxError, UnicodeError, ValueError):
                parse_failures += 1
                continue
            keys = set(before_groups) | set(after_groups)
            for key in sorted(keys):
                old_group = before_groups.get(key, [])
                new_group = after_groups.get(key, [])
                for occurrence in range(max(len(old_group), len(new_group))):
                    old = old_group[occurrence] if occurrence < len(old_group) else None
                    new = new_group[occurrence] if occurrence < len(new_group) else None
                    old_features = old.features if old else set()
                    new_features = new.features if new else set()
                    for direction, features, transaction in (
                        ("added", new_features - old_features, new),
                        ("removed", old_features - new_features, old),
                    ):
                        if transaction is None:
                            continue
                        for feature in sorted(features):
                            events.append(
                                HistoryEvent(
                                    repository_id=spec.id,
                                    commit=commit,
                                    parent=parent,
                                    path=path,
                                    direction=direction,
                                    kind=transaction.kind,
                                    name=transaction.name,
                                    scope=transaction.scope,
                                    feature=feature,
                                    entity_existed=old is not None and new is not None,
                                    split=split,
                                    line=transaction.feature_lines.get(feature, transaction.lineno),
                                    entity_occurrence=occurrence,
                                )
                            )
    summary = {
        "repository": spec.repository,
        "pinned_commit": spec.commit,
        "requested_commits": spec.history_commits,
        "available_commits": len(commits),
        "parsed_commits": parsed_commits,
        "skipped_large_commits": skipped_commits,
        "changed_python_files": changed_files_total,
        "parse_failures": parse_failures,
        "event_count": len(events),
        "train_event_count": sum(event.split == "train" for event in events),
        "test_event_count": sum(event.split == "test" for event in events),
    }
    return events, summary
