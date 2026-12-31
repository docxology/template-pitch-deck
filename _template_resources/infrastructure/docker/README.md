## `infrastructure/docker/`

Docker assets for running the repository in a container.

The development image uses Python 3.14 and checksum-verified uv 0.13.12.
The root `.python-version` is copied before dependency installation so the
container uses the repository's declared runtime. Verify an actual container
build and runtime before claiming operational acceptance.

### Start

The Compose file resolves its build context and source bind mount to the
repository root (`../../../` from this directory), where `pyproject.toml`,
`uv.lock` and `.python-version` are all tracked. Run it from the repository
root:

```bash
docker compose -f _template_resources/infrastructure/docker/docker-compose.yml --profile dev up --build -d
```

Verify that all three dependency inputs exist in the context before invoking
Compose; the Dockerfile copies them before installing dependencies. Native
container execution remains an optional environment check.
