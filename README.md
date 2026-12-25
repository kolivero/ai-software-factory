# ai-software-factory

Turns tickets into draft pull requests with AI agents. Move a card on a GitHub Project board to
"Ready for agent": one agent plans the change, another writes the code, a third reviews it, and a
person decides whether to merge.

**Status:** early development. The Python project and a local cluster running Temporal,
LiteLLM, an idle worker and a stub receiver exist; the workflow and the agents do not yet.

## Design

- **GitHub App:** sends webhooks when a card moves, and gives agents short-lived access tokens.
- **Temporal:** runs one durable workflow per ticket, so work survives a crash or restart.
- **Kubernetes Jobs:** each agent step runs in its own container with a time limit.
- **LiteLLM:** the gateway to the models, with a spending limit per ticket.

## How a ticket flows

This is the intended flow. Most of it is not built yet: see the status above.

```mermaid
sequenceDiagram
    autonumber
    actor Person
    participant GitHub
    participant Receiver
    participant Temporal
    participant Worker
    participant Job as Agent Job
    participant LiteLLM

    Person->>GitHub: Move card to "Ready for agent"
    GitHub->>Receiver: Webhook: projects_v2_item
    Receiver->>Receiver: Verify signature
    Receiver->>Temporal: Start workflow ticket-{issue number}
    Note over Receiver,Temporal: One workflow per ticket, so a repeated webhook starts nothing new
    Temporal->>Worker: Workflow tasks, picked up by the worker

    Worker->>GitHub: Read issue, get short-lived access token
    Worker->>LiteLLM: Create a key with the ticket's budget
    Note over Job,LiteLLM: Each agent runs in its own Job and reaches models only through LiteLLM

    Worker->>Job: Run planner
    Job->>LiteLLM: Model calls
    Job-->>Worker: Implementation plan
    Worker->>GitHub: Post plan on the issue

    Worker->>Job: Run coder with the issue and plan
    Job->>LiteLLM: Model calls
    Job->>GitHub: Push branch agent/... once tests pass
    Job-->>Worker: Result
    Worker->>GitHub: Open draft pull request

    loop Review, at most 2 rounds of changes
        Worker->>Job: Run reviewer
        Job->>LiteLLM: Model calls
        Job-->>Worker: Approve, or a list of comments
        opt Changes requested
            Worker->>GitHub: Post comments on the pull request
            Worker->>Job: Run coder with the comments
            Job->>LiteLLM: Model calls
            Job->>GitHub: Push fixes
            Job-->>Worker: Result
        end
    end

    Worker->>GitHub: Move card to "In review"
    Person->>GitHub: Merge or close the pull request
    GitHub->>Receiver: Webhook: pull_request closed
    Receiver->>Temporal: Signal the workflow
    Temporal->>Worker: Resume the workflow
    opt Merged
        Worker->>GitHub: Move card to "Done"
    end
```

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
kubectl. Copy `.env.example` to `.env` and fill in at least `ANTHROPIC_API_KEY`,
`LITELLM_MASTER_KEY` and `POSTGRES_PASSWORD`.

```
just up        # create the cluster, load the secrets and start Tilt
just secrets   # load the secrets again after editing .env
just down      # delete the cluster and everything in it
```

A change under `src/` rebuilds the factory image and replaces the worker and the receiver. The receiver
answers on http://localhost:8000/healthz. Its local settings are in
`deploy/overlays/local/kustomization.yaml`.

The Tilt dashboard is at http://localhost:10350 and the Temporal UI at http://localhost:8233. The
Temporal dev server keeps its history in memory, so restarting its pod loses all workflows. Ctrl-C stops Tilt but leaves the cluster running.
`just up` switches your current kubectl context to `kind-factory`.

Running pods keep the old secrets after `just secrets`, so restart what uses them, such as with
`kubectl --context kind-factory -n factory rollout restart deployment litellm`. PostgreSQL reads its
password only when it creates the database: to change it, run `just down` first.

LiteLLM listens on http://localhost:4000, with an admin page at `/ui`. PostgreSQL holds its records,
which are lost with the cluster. To send a test request to a model, which costs a little:

```
sed -n 's/^LITELLM_MASTER_KEY=/Authorization: Bearer /p' .env |
    curl http://localhost:4000/v1/chat/completions -H @- -H 'Content-Type: application/json' \
    -d '{"model": "coder", "max_tokens": 200, "messages": [{"role": "user", "content": "Say hello"}]}'
```

## Configuration

Settings come from environment variables and are validated at startup. `.env.example` lists them
all. Copy it to `.env`, which git ignores, and never commit real values.
