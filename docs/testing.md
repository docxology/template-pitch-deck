# tests/

No-mocks test suite for `src/`, 90%+ coverage required.

| File | Covers |
|------|--------|
| `test_paths.py` | Repo-root discovery |
| `test_deck_tokens.py` | Live repo-fact sourcing |
| `test_token_resolution.py` | `{{TOKEN}}` substitution + raise-on-missing |
| `test_cliche_lint.py` | Word-boundary cliché denylist |
| `test_content_loader.py` | YAML → `DeckContent` token resolution |
| `test_deck_audit.py` | Shared token+cliche audit |
| `test_diligence_audit.py` | Fact-token → citation coverage |
| `test_render_orchestration.py` | Real end-to-end render (writes real PDF/PPTX) |
| `test_chart_rendering.py` | `src/template_pitch_deck/chart_rendering.py`'s three matplotlib charts (coverage bar, coverage scatter, infra subpackage donut) write real, distinct image bytes |
| `test_coverage_chart_data.py` | `src/template_pitch_deck/coverage_chart_data.py` parses real per-exemplar coverage rows from `docs/_generated/COUNTS.md`, sorted and validated |
| `test_infra_facts.py` | `src/template_pitch_deck/infra_facts.py`'s live `infrastructure/` subpackage/file introspection and token reconciliation against a real git checkout |
| `test_standalone_slides.py` | `src/template_pitch_deck/standalone_slides.py`'s per-slide standalone Markdown pages, QR-URL attachment, and path-traversal rejection |

`conftest.py` puts this project's `src/` and the monorepo root on
`sys.path` regardless of which `pyproject.toml` pytest resolves as its
rootdir/configfile for a given invocation.

In addition to the [monorepo checks](https://github.com/docxology/template),
[standalone CI](../.github/workflows/ci.yml) checks out the pinned template,
syncs the locked environment and runs pytest with a 90% coverage threshold.
[Manuscript validation](../.github/workflows/manuscript-validation.yml) checks
source files and rendered hashes separately.
