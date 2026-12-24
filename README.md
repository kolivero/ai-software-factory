# ai-software-factory

Turns tickets into draft pull requests with AI agents. Move a card on a GitHub Project board to
"Ready for agent": one agent writes the code, another reviews it, and a person decides whether to
merge.

**Status:** early development. The Python project and its settings exist; the workflow, the agents
and the local cluster do not yet.

## Design

- **GitHub App:** sends webhooks when a card moves, and gives agents short-lived access tokens.
- **Temporal:** runs one durable workflow per ticket, so work survives a crash or restart.
- **Kubernetes Jobs:** each agent step runs in its own container with a time limit.
- **LiteLLM:** the gateway to the models, with a spending limit per ticket.

## Development

You need [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/). uv installs the right
Python version by itself.

```
just          # list the commands
just test     # run the tests
just lint     # check lint rules and formatting
just format   # fix and format the code
```

## Configuration

Settings come from environment variables and are validated at startup. `.env.example` lists them
all. Copy it to `.env`, which git ignores, and never commit real values.
