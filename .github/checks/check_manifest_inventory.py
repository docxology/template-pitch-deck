"""Regenerate or verify the standalone export and publication-tree inventories.

Both inventories are derived from the same bounded tracked-file snapshot:

* ``.template-export.json`` records every tracked file except the two inventory
  files themselves (the canonical exporter runs before the ownership inventory
  exists, and an inventory cannot contain its own digest).
* ``.template-publication-tree.json`` records every tracked file except itself,
  including the export manifest it accompanies.

Run with ``--write`` to regenerate both files from the current tracked tree.
Without ``--write`` the script verifies the committed inventories and exits
nonzero on any membership, digest or mode difference.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
import subprocess
import sys
from pathlib import Path

EXPORT_NAME = ".template-export.json"
PUBLICATION_NAME = ".template-publication-tree.json"
EXCLUDED = {EXPORT_NAME, PUBLICATION_NAME}


def _git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(
        ["git", "-C", str(root), *args],
        stdin=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )


def tracked_files(root: Path) -> list[str]:
    """Return the tracked tree, including staged or unstaged new files."""
    raw = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    names = {part.decode("utf-8") for part in raw.split(b"\0") if part}
    for name in names:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"inventory path is not a regular file: {name}")
        if name in EXCLUDED:
            continue
    return sorted(names)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _mode(path: Path) -> int:
    return 0o755 if path.stat().st_mode & stat.S_IXUSR else 0o644


def _read_json(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return payload


def _head(root: Path) -> str:
    return _git(root, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()


def build_export(root: Path, files: list[str], source_commit: str | None) -> dict:
    export_path = root / EXPORT_NAME
    manifest = _read_json(export_path)
    manifest["files"] = {
        name: _sha256(root / name) for name in files if name not in EXCLUDED
    }
    if source_commit is not None:
        manifest["source_commit"] = source_commit
    return manifest


def build_publication(root: Path, files: list[str]) -> dict:
    publication_path = root / PUBLICATION_NAME
    manifest = _read_json(publication_path)
    manifest["files"] = {
        name: {"mode": _mode(root / name), "sha256": _sha256(root / name)}
        for name in files
        if name != PUBLICATION_NAME
    }
    return manifest


def write_inventories(root: Path, source_commit: str | None = None) -> None:
    files = tracked_files(root)
    export_path = root / EXPORT_NAME
    publication_path = root / PUBLICATION_NAME
    export = build_export(root, files, source_commit)
    export_path.write_text(
        json.dumps(export, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    publication = build_publication(root, files)
    publication_path.write_text(
        json.dumps(publication, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def verify_inventories(root: Path) -> list[str]:
    files = tracked_files(root)
    export = _read_json(root / EXPORT_NAME)
    publication = _read_json(root / PUBLICATION_NAME)
    problems: list[str] = []

    expected_export = {name: _sha256(root / name) for name in files if name not in EXCLUDED}
    actual_export = export.get("files")
    if actual_export != expected_export:
        actual = set(actual_export) if isinstance(actual_export, dict) else set()
        expected = set(expected_export)
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            problems.append(f"export manifest omits tracked files: {missing[:10]}")
        if extra:
            problems.append(f"export manifest lists untracked files: {extra[:10]}")
        for name in sorted(expected & actual):
            if actual_export[name] != expected_export[name]:
                problems.append(f"export manifest digest mismatch: {name}")

    expected_publication = {
        name: {"mode": _mode(root / name), "sha256": _sha256(root / name)}
        for name in files
        if name != PUBLICATION_NAME
    }
    actual_publication = publication.get("files")
    if actual_publication != expected_publication:
        actual = set(actual_publication) if isinstance(actual_publication, dict) else set()
        expected = set(expected_publication)
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            problems.append(f"publication manifest omits tracked files: {missing[:10]}")
        if extra:
            problems.append(f"publication manifest lists untracked files: {extra[:10]}")
        for name in sorted(expected & actual):
            if actual_publication[name] != expected_publication[name]:
                problems.append(f"publication manifest record mismatch: {name}")

    if publication.get("destination") != {
        "branch": "main",
        "repository": "https://github.com/docxology/template-pitch-deck",
    }:
        problems.append("publication manifest destination changed")
    if export.get("schema_version") != 2 or export.get("source_project") != "templates/template_pitch_deck":
        problems.append("export manifest schema or source project changed")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--write", action="store_true", help="rewrite both inventories from the tracked tree")
    parser.add_argument("--source-commit", help="source commit recorded in the export manifest when writing")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.write:
        write_inventories(root, args.source_commit if args.source_commit is not None else _head(root))
        print(f"Wrote {EXPORT_NAME} and {PUBLICATION_NAME}")
        return 0
    problems = verify_inventories(root)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("OK: export and publication manifests match the tracked tree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
