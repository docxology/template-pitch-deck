# AGENTS — scripts/

- These are **thin orchestrators**. Content/validation logic belongs in
  `src/`; layout/rendering logic belongs in `infrastructure/rendering/`.
  Neither belongs here.
- Keep numeric prefixes for Stage 02's execution order. Run the content audit,
  generate diagrams, [generate charts](16_generate_charts.py), render the decks,
  then run the diligence audit. The diagram and chart scripts write assets to
  `output/figures/` before deck rendering. Follow the [standalone build guide](../docs/build.md)
  when replaying the sequence by hand.
- Use `_bootstrap.setup_paths()` / `get_logger()` so scripts work both
  standalone and under the orchestrator.
- Exit non-zero on real failure; never mask an error with `|| true`.
- `20_render_decks.py` must never claim success without the real six-artifact
  count matching (`src/render_orchestration.py::render_all_decks` raises if
  it doesn't).
