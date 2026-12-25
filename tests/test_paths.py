"""No-mocks tests for src/template_pitch_deck/paths.py."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from template_pitch_deck.paths import data_repo_root, locate_repo_root, manuscript_source_dir, project_root


def test_locate_repo_root_finds_real_repo_from_this_project():
    root = data_repo_root(project_root())
    assert locate_repo_root(root / "projects/templates/template_pitch_deck") == root
    assert (root / "infrastructure").is_dir()
    assert (root / "pyproject.toml").is_file()


def test_locate_repo_root_sibling_fallback(tmp_path: Path):
    # `locate_repo_root` falls back to checking parents[2] / "template" — the
    # standalone-checkout convention where a project's own repo (e.g. a
    # `template_pitch_deck` standalone clone) sits as a sibling of the
    # monorepo checkout (named "template") under a common parent directory.
    # No infrastructure/ exists anywhere upward from `start` itself; only the
    # sibling "template" directory has one.
    fake_monorepo = tmp_path / "template"
    (fake_monorepo / "infrastructure").mkdir(parents=True)
    start = tmp_path / "standalone_checkout" / "a" / "b"
    start.mkdir(parents=True)

    found = locate_repo_root(start)
    assert found == fake_monorepo.resolve()


def test_locate_repo_root_raises_when_nothing_found(tmp_path: Path):
    isolated = tmp_path / "nowhere" / "near" / "a" / "repo"
    isolated.mkdir(parents=True)
    with pytest.raises(FileNotFoundError):
        locate_repo_root(isolated)


def test_locate_repo_root_raises_cleanly_on_shallow_path_with_few_parents():
    """A path shallow enough that `parents[2]` would raise IndexError must
    still surface the intended FileNotFoundError, not an IndexError."""
    with pytest.raises(FileNotFoundError):
        locate_repo_root(Path("/"))


def test_project_root_returns_template_pitch_deck_directory():
    # The standalone GitHub repo is legitimately named `template-pitch-deck`
    # (hyphenated, matching every other exemplar's repo-slug convention),
    # while the monorepo checkout uses `template_pitch_deck` (underscored,
    # matching the Python package name) — accept either so this test is
    # true from both deployment contexts, not just the monorepo one.
    root = project_root()
    assert root.name in ("template_pitch_deck", "template-pitch-deck")
    assert (root / "src").is_dir()
    assert manuscript_source_dir(root).is_dir()


def test_manuscript_source_dir_prefers_docs_manuscript_and_falls_back(tmp_path: Path):
    (tmp_path / "docs" / "manuscript").mkdir(parents=True)
    (tmp_path / "manuscript").mkdir()
    assert manuscript_source_dir(tmp_path) == tmp_path / "docs" / "manuscript"

    legacy = tmp_path / "legacy"
    (legacy / "manuscript").mkdir(parents=True)
    assert manuscript_source_dir(legacy) == legacy / "manuscript"


def test_render_script_help_is_read_only():
    root = project_root()
    result = subprocess.run(
        [sys.executable, str(root / "scripts" / "20_render_decks.py"), "--help"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "usage:" in result.stdout
    assert "wrote PDF" not in result.stdout
