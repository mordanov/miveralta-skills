# Test patterns

Illustrative; adapt names. Rule text lives in `<platform>/standards/testing.md`.

## pytest config (pyproject.toml)
```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
markers = [
  "unit: fast tests without I/O",
  "integration: tests that use PostgreSQL or real wiring",
]
```

## Database name guard (conftest.py)
```python
import os
import pytest

@pytest.fixture(scope="session")
def database_url() -> str:
    url = os.environ["TEST_DATABASE_URL"]  # test settings only; never the production URL
    name = url.rsplit("/", 1)[-1].split("?")[0]
    if not name.endswith("_test"):
        pytest.exit(f"refusing to run: database '{name}' does not end with _test")
    return url
```

## Per-test isolation
- Wrap each test in a transaction and roll back, or truncate tables in a function-scoped fixture.
- Create the schema once per session with `alembic upgrade head`, not `create_all`.

## Mocking external systems
- HTTP: `respx` or `httpx.MockTransport`. Telegram: `AsyncMock` for `Update` and `Bot`. Never call the network.
- Mock at the boundary adapter, not deep inside your own code.

## CI database service (GitHub Actions job `test`)
Use a `postgres:<same major as production>` service with a health check, and set `TEST_DATABASE_URL` to a `*_test` database.

## Coverage
`uv run pytest --cov=app --cov-report=term-missing`. Report only. A gate needs a recorded reason (D-13).
