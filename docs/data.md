# Evidence data

The [data directory](../data/README.md) holds manuscript-facing source facts.
Its [claim ledger](../data/claim_ledger.yaml) records slide budgets, the page
aspect ratio, and coverage floors. Its two coverage entries retain historical
source labels pointing to `.github/workflows/ci.yml`. At the exact monorepo
revision exported here, the [CI workflow](https://github.com/docxology/template/blob/5dacf2fbd214bd99998858d34a8e4df0155726d6/.github/workflows/ci.yml#L228-L237)
runs infrastructure tests [with coverage disabled](https://github.com/docxology/template/blob/5dacf2fbd214bd99998858d34a8e4df0155726d6/infrastructure/core/testing/ci_infra.py#L357-L363)
and delegates [optional exemplar coverage measurement](https://github.com/docxology/template/blob/5dacf2fbd214bd99998858d34a8e4df0155726d6/.github/workflows/ci.yml#L430-L437)
when explicitly requested.

The [Template testing standards](https://github.com/docxology/template/blob/5dacf2fbd214bd99998858d34a8e4df0155726d6/docs/rules/testing_standards.md#L13-L16)
set the policy floors at 60% for infrastructure and 90% for project code. The
[project configuration](../pyproject.toml) sets the standalone floor at
90%.

Generated deck data goes under `output/`.
