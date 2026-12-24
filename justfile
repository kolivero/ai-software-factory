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
