# API documentation maintenance

Follow the [parent docs instructions](../AGENTS.md). Check callable names,
default values, return types and failure behavior against the
[actual package](../../src/template_pitch_deck/) and
[script wrappers](../../scripts/). Keep the project root, staged manuscript,
Template source reference and installed SDK distinct in examples.

When a contract changes, update the API guide and the relevant
[source](../source.md) or [script](../scripts.md) guide. Use the
[verification guide](../testing.md) for native behavior and the
[build guide](../build.md#render-the-manuscript) for the descriptive
manuscript's pinned reader. Record the checks actually exercised.
