cluster := "factory"

# List the available commands
default:
    @just --list

# Run the tests; extra arguments go to pytest, such as: just test -k config
test *args:
    uv run pytest {{ args }}

# Check lint rules and formatting without changing anything
lint:
    uv run ruff check .
    uv run ruff format --check .

# Fix what Ruff can fix, and format the code
format:
    uv run ruff check --fix .
    uv run ruff format .

# Start the local platform: create the cluster if it is missing
up:
    #!/usr/bin/env bash
    set -euo pipefail
    if kind get clusters --quiet | grep -qx {{ cluster }}; then
        echo "Cluster {{ cluster }} already exists"
        exit 0
    fi
    # kind has no option for plain output, so turn its symbols into ASCII and drop the emoji
    kind create cluster --name {{ cluster }} --config deploy/kind.yaml --wait 2m 2>&1 |
        perl -pe 'BEGIN { $| = 1 } s/✓/[ok]/; s/•/[..]/; s/≤/<=/; s/[^\x00-\x7F]+//g; s/ +$//'

# Delete the local cluster and everything in it
down:
    kind delete cluster --name {{ cluster }}
