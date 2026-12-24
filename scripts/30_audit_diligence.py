#!/usr/bin/env python3
"""Stage-02 analysis: diligence audit — every fact-bearing slide must cite its source.

Runs after content/token audit and rendering (lexicographically last) so a
missing citation is caught even if token resolution and cliche linting both
passed. Exits non-zero if any slide referencing a live-sourced fact token
(PITCH_SUBJECT_*/EXEMPLAR_*) has no `source` field.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _bootstrap import get_logger, project_root, setup_paths  # noqa: E402

setup_paths()
logger = get_logger("pitch_deck.diligence")

DECK_LENGTHS = ("short", "medium", "long")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pitch-subject", default=None, help="Opt-in configured subject to audit")
    args = parser.parse_args(argv)

    from template_pitch_deck.content_loader import load_deck_yaml
    from template_pitch_deck.diligence_audit import diligence_rows, uncited_fact_slides
    from template_pitch_deck.paths import data_repo_root, manuscript_source_dir, verify_reference_inputs
    from template_pitch_deck.render_orchestration import (
        audit_subject_targets,
        configured_deck_lengths,
        load_deck_config,
    )

    root = project_root()
    repo_root = data_repo_root(root)
    manuscript_dir = manuscript_source_dir(root)
    deck_config = load_deck_config(root)
    lengths = configured_deck_lengths(deck_config)
    targets = audit_subject_targets(root, args.pitch_subject)

    had_gap = False
    for subject, content_prefix in targets:
        for length in lengths:
            content_path = manuscript_dir / f"{content_prefix}_{length}.yaml"
            if not content_path.is_file():
                logger.error("Missing deck content file: %s", content_path)
                had_gap = True
                continue

            raw = load_deck_yaml(content_path)
            rows = diligence_rows(raw, repo_root)
            n_needs = sum(1 for r in rows if r["needs_citation"])
            n_cited = sum(1 for r in rows if r["needs_citation"] and r["has_citation"])

            gaps = uncited_fact_slides(raw, repo_root)
            if gaps:
                had_gap = True
                for gap in gaps:
                    logger.error(
                        "[%s:%s] slide %d (%r) cites a fact but has no `source`",
                        subject,
                        length,
                        gap["index"],
                        gap["title"],
                    )
            logger.info("[%s:%s] diligence coverage: %d/%d fact-bearing slides cited", subject, length, n_cited, n_needs)

    verify_reference_inputs()
    if had_gap:
        logger.error("Diligence audit FAILED — see above.")
        return 1

    logger.info(
        "Diligence audit passed for %s",
        ", ".join(f"{subject}:{length}" for subject, _ in targets for length in lengths),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
