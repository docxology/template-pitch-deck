#!/usr/bin/env python3
"""Stage-02 analysis: audit deck content for unresolved tokens and cliche.

Runs before rendering (lexicographically before ``20_render_decks.py``) so a
broken content source fails the pipeline loudly instead of shipping a PDF/PPTX
with a literal ``{{TOKEN}}`` or a stock pitch-deck phrase. Exits non-zero on
either failure class; prints a per-length, per-check summary to stdout.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _bootstrap import get_logger, project_root, setup_paths  # noqa: E402

setup_paths()
logger = get_logger("pitch_deck.audit")

DECK_LENGTHS = ("short", "medium", "long")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pitch-subject", default=None, help="Opt-in configured subject to audit")
    args = parser.parse_args(argv)

    from template_pitch_deck.content_loader import load_deck_yaml
    from template_pitch_deck.deck_audit import audit_deck
    from template_pitch_deck.deck_tokens import build_deck_tokens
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

    had_failure = False
    for subject, content_prefix in targets:
        tokens = build_deck_tokens(repo_root, pitch_subject=subject)
        for length in lengths:
            content_path = manuscript_dir / f"{content_prefix}_{length}.yaml"
            if not content_path.is_file():
                logger.error("Missing deck content file: %s", content_path)
                had_failure = True
                continue

            raw = load_deck_yaml(content_path)
            result = audit_deck(length, raw, tokens)

            if result.unresolved_error:
                logger.error("[%s:%s] token resolution FAILED: %s", subject, length, result.unresolved_error)
                had_failure = True
                continue

            if result.cliche_hits:
                logger.error("[%s:%s] cliche lint FAILED: %s", subject, length, result.cliche_hits)
                had_failure = True
                continue

            logger.info(
                "[%s:%s] audit OK (%d text fields, 0 cliche hits)",
                subject,
                length,
                len(result.resolved_texts or {}),
            )

    verify_reference_inputs()
    if had_failure:
        logger.error("Deck content audit FAILED — see above.")
        return 1

    logger.info(
        "Deck content audit passed for %s",
        ", ".join(f"{subject}:{length}" for subject, _ in targets for length in lengths),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
