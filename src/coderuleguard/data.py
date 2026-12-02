from __future__ import annotations

import io
import json
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path

from .models import RepositorySpec


def load_repository_specs(path: Path) -> list[RepositorySpec]:
    values = json.loads(path.read_text(encoding="utf-8"))
    return [RepositorySpec.from_dict(value) for value in values]


def find_repository_root(directory: Path) -> Path:
    children = sorted(path for path in directory.iterdir() if path.is_dir() and path.name != ".git")
    files = [
        path
        for path in directory.iterdir()
        if path.is_file() and path.name != ".complete"
    ]
    if len(children) == 1 and not files:
        return children[0]
    return directory


def snapshot_path(source_root: Path, repository_id: str) -> Path:
    candidate = source_root / repository_id
    if not candidate.is_dir():
        raise FileNotFoundError(f"missing snapshot directory: {candidate}")
    root = find_repository_root(candidate)
    if not any(root.rglob("*.py")):
        raise FileNotFoundError(f"snapshot contains no Python source: {root}")
    return root


def _safe_extract(archive: zipfile.ZipFile, destination: Path) -> None:
    root = destination.resolve()
    for member in archive.infolist():
        target = (destination / member.filename).resolve()
        if root not in target.parents and target != root:
            raise ValueError(f"unsafe archive member: {member.filename}")
    archive.extractall(destination)


def download_snapshot(spec: RepositorySpec, source_root: Path) -> Path:
    destination = source_root / spec.id
    marker = destination / ".complete"
    if marker.exists() and marker.read_text(encoding="utf-8").strip() == spec.commit:
        root = find_repository_root(destination)
        if any(root.rglob("*.py")):
            return root
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    url = f"https://github.com/{spec.repository}/archive/{spec.commit}.zip"
    request = urllib.request.Request(url, headers={"User-Agent": "CodeRuleGuard/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response:
        payload = response.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        _safe_extract(archive, destination)
    marker.write_text(spec.commit, encoding="utf-8")
    return find_repository_root(destination)


def _run_git(arguments: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=cwd,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip()


def fetch_history(spec: RepositorySpec, history_root: Path) -> Path:
    destination = history_root / spec.id
    destination.mkdir(parents=True, exist_ok=True)
    if not (destination / ".git").exists():
        _run_git(["init"], cwd=destination)
        _run_git(["remote", "add", "origin", f"https://github.com/{spec.repository}.git"], cwd=destination)
    depth = max(spec.history_commits + 5, 10)
    _run_git(["fetch", "--force", "--depth", str(depth), "origin", spec.commit], cwd=destination)
    _run_git(["checkout", "--detach", "--force", "FETCH_HEAD"], cwd=destination)
    resolved = _run_git(["rev-parse", "HEAD"], cwd=destination)
    if resolved != spec.commit:
        raise RuntimeError(f"history checkout mismatch for {spec.id}: {resolved}")
    return destination
