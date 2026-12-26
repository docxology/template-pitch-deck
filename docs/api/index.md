# API index — template-pitch-deck

| Module | Path |
| --- | --- |
| `__init__.py` | `src/template_pitch_deck/__init__.py` |
| `chart_rendering.py` | `src/template_pitch_deck/chart_rendering.py` |
| `cliche_lint.py` | `src/template_pitch_deck/cliche_lint.py` |
| `content_loader.py` | `src/template_pitch_deck/content_loader.py` |
| `coverage_chart_data.py` | `src/template_pitch_deck/coverage_chart_data.py` |
| `deck_audit.py` | `src/template_pitch_deck/deck_audit.py` |
| `deck_tokens.py` | `src/template_pitch_deck/deck_tokens.py` |
| `diligence_audit.py` | `src/template_pitch_deck/diligence_audit.py` |
| `infra_facts.py` | `src/template_pitch_deck/infra_facts.py` |
| `paths.py` | `src/template_pitch_deck/paths.py` |
| `render_orchestration.py` | `src/template_pitch_deck/render_orchestration.py` |
| `standalone_slides.py` | `src/template_pitch_deck/standalone_slides.py` |
| `token_resolution.py` | `src/template_pitch_deck/token_resolution.py` |

## Commands

| Command | Purpose |
| --- | --- |
| `python -I -m pytest tests/ --cov=src --cov-fail-under=90` | Complete standalone own-suite command (prepared root) |
| `uv run --locked --extra dev pytest tests/ -q` | Local test run with locked SDK dependency |
| `docs/standalone.md` / `docs/build.md` | Standalone preparation and render/validate workflow |
