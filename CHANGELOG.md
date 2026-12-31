# Changelog

All notable changes to template-pitch-deck are documented in this file. The
format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Standalone CI workflow pinned to the declared 5.3.0 Template SDK commit.
- Publication metadata consistency test binding `docs/standalone.md` to
  `docs/manuscript/config.yaml`.

### Changed

- `pyproject.toml`/`uv.lock` now pin the SDK as an immutable git commit
  (`107bb62db19fa293f1d0520323faa6a79fd8d5a1`) instead of the monorepo-relative
  editable `../../..` source.
- Regenerated publication index reports the intended config version `2.0.0`.
- Marked completed WR-01/WR-02 backlog rows done.
- Resolved standalone TODO, skill, web-render and manuscript links, and
  regenerated the tracked web render and composition receipt with the
  canonical renderer (including the methodology page).
- Regenerated `output/reports/artifact_manifest.json` from the current output
  tree and both `.template-export.json` / `.template-publication-tree.json`
  inventories from the tracked tree.
- Pointed the vendored Compose build context and bind mount at the repository
  root, and added the declared `.python-version` input for the Dockerfile.

## [2.0.0] - 2026-12-26

Package metadata version alignment for the docxology public-repository standard compliance release. Zenodo publication status is unchanged: v2.0.0 remains the intended release and v1.0.0 remains the archived DOI edition.

## [1.0.0] - 2026-07-12

### Added

- Initial published pitch-deck exemplar: token-resolved short/medium/long PDF
  and PPTX decks, per-slide diligence citations, standalone slide pages and QR
  deep-links, cliché lint, and deterministic rendering.
