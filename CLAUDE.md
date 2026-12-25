# ai-software-factory

## Overview

Turns tickets on a GitHub Project board into reviewed draft pull requests, using AI agents. `README.md` has the design and says what exists so far; update it when that changes.

## Stack

- Python 3.13, managed with uv. Add packages with `uv add` (`uv add --dev` for tools), never `pip install`, and never edit `uv.lock` by hand.
- Pydantic checks data that comes from outside the program.
- Ruff lints and formats. There is no separate formatter or import sorter.
- Pyright checks types, in standard mode.

## Layout

The project is named `ai-software-factory`, but the package is `factory`, in `src/factory`. Create a folder only when something needs it.

## Commands

- Set up: `uv sync`
- All tests: `just test`
- Some tests: `just test -k config`
- Lint, format and type check, changes nothing: `just lint`
- Fix and format: `just format`
- Local platform: `just up` (keeps running until Ctrl-C), `just secrets`, `just down`

## Conventions

- Whatever differs between environments is a field in `Settings` (`src/factory/config.py`), required and without a default. Don't read `os.environ` elsewhere, and never branch on the environment's name.
- A new setting also goes in `.env.example`, without a value, and in `VALID` in `tests/test_config.py`.
- Tests don't depend on the developer's own environment: set variables with `monkeypatch`.
- Type hints on every function, including tests.
- In scripts, always pass `--context` to `kubectl` and `tilt`, so they can't act on another cluster.
- Each component gets its own Kubernetes Secret with only the keys it needs. They are listed in the `secrets` recipe.

## Gotchas

- `Settings` reads environment variables only. It does not load `.env`.
- Get settings with `load_settings()`. Pyright rejects a bare `Settings()`.
- An empty variable counts as missing.
- The Anthropic API key is for LiteLLM only. Factory code and agent containers must never receive it.
- The repository uses SHA-256 git objects: commit ids have 64 characters. Check that a git library supports this before adding it.

## Verification

`just lint` and `just test` both pass.
