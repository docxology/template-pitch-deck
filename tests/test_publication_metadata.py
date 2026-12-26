"""Generated publication metadata must match the manuscript config source."""

from __future__ import annotations

import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_standalone_publication_index_config_version_matches_config_yaml():
    config = yaml.safe_load((ROOT / "docs" / "manuscript" / "config.yaml").read_text(encoding="utf-8"))
    standalone = (ROOT / "docs" / "standalone.md").read_text(encoding="utf-8")
    match = re.search(r"^- Config version: `([^`]+)`", standalone, re.MULTILINE)
    assert match is not None
    assert match.group(1) == config["paper"]["version"]
    assert config["publication"]["intended_version"] == config["paper"]["version"]
