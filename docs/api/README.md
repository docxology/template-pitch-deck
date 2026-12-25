# Pitch Deck API and commands

The [project metadata](../../pyproject.toml) declares Python 3.14 or later
and the Template 5.3.0 SDK. Import callables from modules under
[`template_pitch_deck`](../../src/template_pitch_deck/__init__.py). The
package root has no callable re-exports or installed console command.
The repository scripts are the command-line entry points.

## Inputs and runtime roots

- The standalone export tracks the authored deck YAML and config in
  [`docs/manuscript/`](../manuscript/README.md). Native producers read the
  directory returned by `paths.manuscript_source_dir()`, which prefers
  `docs/manuscript/` and falls back to a legacy `manuscript/` directory. No
  staging or copying step is required. See the
  [authoring guide](../authoring.md).
- The project root supplies presentation inputs and receives `output/`.
  A separate Template source root supplies rosters, coverage reports,
  subject configs and repository counts. Follow the
  [standalone SDK and source DATA contract](../../AGENTS.md#standalone-complete-source-data)
  for a complete native run. The SDK supplies executable rendering code
  and the source reference supplies data.
- The [manuscript build](../build.md#render-the-manuscript) runs the shared
  Template reader for the descriptive paper. It uses a separate selector
  and produces the paper's PDF and HTML. The commands below produce the
  subject's presentation decks and their supporting files.

## Command-line entry points

Run the scripts with the prepared project's Python. Each script locates its
own project root from its file. The [script guide](../scripts.md) describes
Stage 02 ordering.

| Script | Options, result and failure |
| --- | --- |
| [`10_audit_deck_content.py`](../../scripts/10_audit_deck_content.py) | Accepts `--pitch-subject NAME`; otherwise audits all configured subjects from `project_config.deck.subjects`. Checks every configured `deck.lengths` content file for missing input, unresolved tokens or cliché hits and returns 1 if any fails. Returns 0 after all pass. |
| [`15_generate_diagrams.py`](../../scripts/15_generate_diagrams.py) | Writes three required PNG diagrams and prints their paths under `output/figures/`. Returns 1 if any required diagram fails to render. |
| [`16_generate_charts.py`](../../scripts/16_generate_charts.py) | Writes the coverage bar chart, coverage scatter plot and infrastructure donut under `output/figures/`. Writes the row data used for them to `output/data/chart_inputs.json` with `exemplar_coverage` and `infrastructure_python` keys. Prints all four paths and returns 0 after generation and reference checks. |
| [`20_render_decks.py`](../../scripts/20_render_decks.py) | Accepts `--pitch-subject NAME`. With no override, uses `project_config.deck.pitch_subject` or the flagship fallback `template_template`. Renders every configured `deck.lengths` entry. Prints each written PDF or PPTX path after a successful build. Returns 1 on a caught content, citation or rendering failure. |
| [`30_audit_diligence.py`](../../scripts/30_audit_diligence.py) | Accepts `--pitch-subject NAME`; otherwise audits all configured subjects from `project_config.deck.subjects`. Reports citation coverage for every configured `deck.lengths` content file. Returns 1 when a fact-bearing slide has a missing or unresolved local citation. Returns 0 after all pass. |

Both standalone audit scripts and the render command honour
`project_config.deck.lengths` and `project_config.deck.subjects`. Each
accepts `--pitch-subject` to narrow the run to one configured subject.
Missing inputs, dependency imports, and malformed inputs can also stop
commands with an exception.

## Python entry points

### Render a deck

[`render_orchestration.load_deck_config(project_root)`](../../src/template_pitch_deck/render_orchestration.py)
reads `manuscript_source_dir(project_root) / "config.yaml"` (preferring
`docs/manuscript/`, with a legacy `manuscript/` fallback) and returns the
`project_config.deck` mapping. A root-level `deck` or a missing or
non-mapping deck namespace raises `RenderingError`. A missing file or
invalid YAML can raise a file or YAML parser error.

[`render_orchestration.render_all_decks(project_root, repo_root, logger, pitch_subject=None)`](../../src/template_pitch_deck/render_orchestration.py)
returns a `list[Path]` containing each written deck file, in the configured
`project_config.deck.lengths` order, with PDF before PPTX for a given length.
`repo_root` is the Template source reference. The subject's
`subjects.<subject>.content_prefix` selects the input filename prefix, with
`deck_content` as the fallback. The renderer validates and uses
`configured_deck_lengths(deck_config)`, so only declared lengths are audited
and rendered.

The format list accepts `pdf` and `pptx` and requires `pdf`. The shipped
[config](../manuscript/config.yaml) declares both formats. A declared PPTX
requires the `python-pptx` runtime dependency. The orchestrator raises
`DeckAuditFailure` for unresolved tokens or cliché matches,
`DiligenceAuditFailure` for fact-bearing slides with invalid citations,
and `RenderingError` for invalid lengths, format or layout failures. It
audits and layout-checks every configured length before writing deck output.
Later file or renderer failures can leave partial output.

[`render_orchestration.render_one_length`](../../src/template_pitch_deck/render_orchestration.py)
is the lower-level entry point. Pass a length and the project, reference,
manuscript, figure, PDF and PPTX paths as keyword arguments along with
`tokens`, SDK `theme`, `source_base_url`, `render_pptx_fn`, `logger` and
optional `content_prefix="deck_content"` and `published_root`. It audits the
selected input, applies its slide budget and uses the supplied PPTX callable
when present. It writes the per-slide Markdown pages and returns the PDF and
any PPTX paths. Callers requiring cross-length preflight use
`render_all_decks`.

Full decks are written as `output/pdf/<subject>_pitch_<length>.pdf` and
`output/pptx/<subject>_pitch_<length>.pptx`. The generated pages are under
`output/slides_standalone/<subject>_<length>/slide_NN.md`. Markdown page
paths are returned by the page writer separately from the deck result.

### Prepare and inspect content

| Module | Inputs, results and failure |
| --- | --- |
| [`content_loader`](../../src/template_pitch_deck/content_loader.py) | `load_deck_yaml(path)` reads UTF-8 YAML. Pass a deck mapping to `raw_deck_texts(raw)` for a field-ID-to-text map, or `build_deck_content(raw, tokens, figures_dir=None)` for the SDK's `DeckContent` with a tuple of `Slide` records. The loader resolves slide prose, joins figure names to the supplied figure directory, and copies the citation field through. |
| [`deck_tokens`](../../src/template_pitch_deck/deck_tokens.py) | `build_deck_tokens(repo_root, pitch_subject="template_template")` returns a string-to-string token map from the Template roster, generated counts, subject config and publication data, and infrastructure facts. Its deck DOI token also reads the bundled pitch-deck config in the reference checkout. Missing required files or rows can raise `FileNotFoundError` or `ValueError`. |
| [`token_resolution`](../../src/template_pitch_deck/token_resolution.py) | `find_tokens(text)` returns token names. `resolve_tokens(text, tokens)` returns substituted text and `resolve_deck_tokens(texts, tokens)` returns a substituted field map. `UnresolvedTokenError` exposes missing names in `tokens`. |
| [`cliche_lint`](../../src/template_pitch_deck/cliche_lint.py) | `lint_text(text)` returns matched phrases from the denylist. `lint_deck_texts(texts)` returns a field-to-matches mapping for flagged fields. |
| [`deck_audit`](../../src/template_pitch_deck/deck_audit.py) | `audit_deck(length, raw, tokens)` returns an `AuditResult` with `length` and `ok`. An unresolved-token result carries `unresolved_error`. A resolved result carries `resolved_texts` and can also carry `cliche_hits`. |
| [`diligence_audit`](../../src/template_pitch_deck/diligence_audit.py) | `diligence_rows(raw, repo_root)` returns rows containing one-based `index`, `title`, `needs_citation`, and `has_citation`. `uncited_fact_slides(raw, repo_root)` filters those rows to citation gaps. The call requires an existing `Path` directory. Relative sources are checked against that directory and HTTP(S) source strings are accepted without a request. `slide_cites_a_fact(slide)` scans the title, bullets, stat, quote and notes fields via `slide_text_blob(slide)`. Title-kind slides are exempt. |

### Charts, slide pages and SDK boundaries

| Module | Inputs and results |
| --- | --- |
| [`coverage_chart_data`](../../src/template_pitch_deck/coverage_chart_data.py) and [`infra_facts`](../../src/template_pitch_deck/infra_facts.py) | `read_all_exemplar_coverage(repo_root)` returns `(name, test_count, coverage_pct)` rows sorted by coverage. `infra_subpackage_python_counts(repo_root)` returns `(name, tracked_count)` rows sorted by count and can raise `InfraIntrospectionError`. `build_infra_tokens(repo_root)` returns the `INFRA_*` string map. |
| [`chart_rendering`](../../src/template_pitch_deck/chart_rendering.py) | `render_coverage_bar_chart`, `render_test_count_vs_coverage_scatter` and `render_infra_subpackage_donut` take a Matplotlib pyplot object, `DeckTheme`, rows and an output path. They save a figure at that path and return the number of input rows. |
| [`standalone_slides`](../../src/template_pitch_deck/standalone_slides.py) | `write_standalone_slides` regenerates one subject/length directory from a budgeted `DeckContent` and returns the paths. `standalone_slide_markdown` formats a single slide. `attach_qr_urls` returns a deck with per-slide QR links when a source base URL is supplied, using `deck.published_root` (or `standalone_slide_relpath`'s default bundled monorepo prefix). `normalize_published_root` validates that prefix. Local page creation does not publish those links. |
| [`paths`](../../src/template_pitch_deck/paths.py) | `manuscript_source_dir(project)` prefers `docs/manuscript/` and falls back to a legacy `manuscript/` directory. `data_repo_root(from_path, *, explicit_root=None)` uses admitted reference DATA when present and otherwise delegates to `locate_repo_root(from_path)` with the selected path. `project_root()` returns the source-local project directory. `reference_tracked_paths(repo_root)` supplies bound inventory when available. `verify_reference_inputs()` rechecks the reference before accepting results. |

Template's [PDF layout and renderer](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/infrastructure/rendering/slide_deck.py)
owns `DeckContent`, `Slide`, `DeckTheme`, slide budgets and layout checks.
The [PPTX adapter](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/infrastructure/rendering/pptx_deck.py)
and [Mermaid PNG renderer](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/infrastructure/rendering/mermaid_figure.py)
supply the other rendering calls. See the [source guide](../source.md) for
module ownership and the [test guide](../testing.md) for verification scope.
