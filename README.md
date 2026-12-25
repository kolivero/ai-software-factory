# ai-software-factory

Turns tickets into draft pull requests with AI agents. Move a card on a GitHub Project board to
"Ready for agent": one agent writes the code, another reviews it, and a person decides whether to
merge.

**Status:** early development. The Python project and a local cluster running Temporal exist; the
workflow and the agents do not yet.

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
just lint     # check lint rules, formatting and types
just format   # fix and format the code
```

## Local platform

You also need Docker (running), [kind](https://kind.sigs.k8s.io/), [Tilt](https://tilt.dev/) and
kubectl. Copy `.env.example` to `.env` and fill in at least `ANTHROPIC_API_KEY` and
`LITELLM_MASTER_KEY`.

```
just up        # create the cluster, load the secrets and start Tilt
just secrets   # load the secrets again after editing .env
just down      # delete the cluster and everything in it
```

The Tilt dashboard is at http://localhost:10350 and the Temporal UI at http://localhost:8233. The
Temporal dev server keeps its history in memory, so restarting its pod loses all workflows. Ctrl-C stops Tilt but leaves the cluster running.
`just up` switches your current kubectl context to `kind-factory`.

## Configuration

Settings come from environment variables and are validated at startup. `.env.example` lists them
all. Copy it to `.env`, which git ignores, and never commit real values.
