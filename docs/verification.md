# Verification — template-pitch-deck

Run from a prepared standalone checkout with the pinned SDK:

```bash
uv sync --locked --extra dev
uv run --locked --extra dev pytest tests/ -q
uv build --wheel
```

The complete own-suite command is `python -I -m pytest tests/ --cov=src --cov-fail-under=90` from a fully prepared standalone root as documented in README/AGENTS. Tests cover token resolution, cliché lint, deck audit, content loading, chart/coverage data, rendering orchestration, standalone slides, provider bootstrap, and publication metadata consistency. `.github/workflows/` runs the standalone CI workflow pinned to the declared Template SDK commit. Manuscript config lists standard_record files and bibliography.
