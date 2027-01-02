# Developer's guide

This guide is for maintainers of bournemouth. It covers running the tests and
the WebSocket wiring. The [README](../README.md) lists the other `make` targets.

## 1. Tests

`make test` runs pytest under xdist (`pytest-xdist`, in the `dev` dependency
group). `PYTEST_XDIST_WORKERS` sets the number of workers and defaults to
`auto`.

By default each test is limited to one second, fixtures included. In a newly
created environment, compiling modules during a test can exceed that on a
loaded machine, so continuous integration sets `UV_COMPILE_BYTECODE=1`.

`.github/workflows/test.yml` runs `uv lock --check` and `make test` on a
GitHub-hosted runner with Python 3.13. It installs `ruff==0.17.8`, `ty==0.0.56`
and `pytest==8.4.0` as standalone tools, because `make tools` looks for them on
`PATH` and they are not all dependencies in `pyproject.toml`.

## 2. WebSocket routing

`falcon-pachinko` records WebSocket routes but gives Falcon's router no
responder for them. `PerConnectionWebSocket` in
`src/bournemouth/websocket_route.py` supplies one and builds a resource for
each connection. Removing it is tracked in
[issue 70](https://github.com/leynos/bournemouth/issues/70).

Falcon picks an error handler by exception type alone, so the handlers in
`src/bournemouth/errors.py` receive WebSocket errors with no response object. An
`HTTPError` is raised again, and Falcon closes the socket with 3000 plus the
status; any other error closes it with 1011. A rejected connection is logged as
`operation=websocket_http_error` with its status, title and path.

## Mutation testing

`.github/workflows/mutation-testing.yml` runs mutmut daily over what changed,
and over everything when started by hand, through the shared `shared-actions`
workflow. It is informational: a surviving mutant points at a test gap and
blocks nothing.
