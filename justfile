cluster := "factory"
context := "kind-" + cluster
namespace := "factory"
env_file := ".env"

# List the available commands
default:
    @just --list

# Run the tests; extra arguments go to pytest, such as: just test -k config
test *args:
    uv run pytest {{ args }}

# Check lint rules, formatting and types without changing anything
lint:
    uv run ruff check .
    uv run ruff format --check .
    uv run pyright

# Fix what Ruff can fix, and format the code
format:
    uv run ruff check --fix .
    uv run ruff format .

# Start the local platform; Ctrl-C stops Tilt and leaves the cluster running
up: _cluster secrets
    @echo "Temporal UI at http://localhost:8233/ once Temporal is ready"
    tilt up --context {{ context }}

# Create the cluster if it is missing
_cluster:
    #!/usr/bin/env bash
    set -euo pipefail
    if kind get clusters --quiet | grep -qx {{ cluster }}; then
        echo "Cluster {{ cluster }} already exists"
        exit 0
    fi
    # kind has no option for plain output, so turn its symbols into ASCII and drop the emoji
    kind create cluster --name {{ cluster }} --config deploy/kind.yaml --wait 2m 2>&1 |
        perl -pe 'BEGIN { $| = 1 } s/✓/[ok]/; s/•/[..]/; s/≤/<=/; s/[^\x00-\x7F]+//g; s/ +$//'

# Copy the secrets from .env into the cluster; run it again after editing .env
secrets:
    #!/usr/bin/env bash
    set -euo pipefail
    names="ANTHROPIC_API_KEY LITELLM_MASTER_KEY POSTGRES_PASSWORD"
    for name in $names; do
        grep -qs "^$name=." {{ env_file }} || { echo "$name is missing or empty in {{ env_file }}" >&2; exit 1; }
    done
    # The password is part of a database URL, where other characters have a meaning of their own
    grep -qE '^POSTGRES_PASSWORD=[A-Za-z0-9]+$' {{ env_file }} || { echo "POSTGRES_PASSWORD may only hold letters and digits" >&2; exit 1; }
    # Values go through pipes, never through arguments, which other processes can see
    apply() { kubectl --context {{ context }} apply --server-side -f -; }
    kubectl create namespace {{ namespace }} --dry-run=client -o yaml | apply
    # secret NAME KEY...: one Secret per component, holding only the keys it needs
    secret() {
        name=$1
        shift
        keys="$*"
        grep -E "^(${keys// /|})=" {{ env_file }} |
            kubectl create secret generic "$name" --namespace {{ namespace }} --from-env-file=/dev/stdin --dry-run=client -o yaml |
            apply
    }
    secret litellm ANTHROPIC_API_KEY LITELLM_MASTER_KEY POSTGRES_PASSWORD
    secret postgres POSTGRES_PASSWORD

# Delete the local cluster and everything in it
down:
    kind delete cluster --name {{ cluster }}
