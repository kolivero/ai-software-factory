# Local development only. `just up` runs this file; the dashboard is at http://localhost:10350.

# Run the tests again whenever the code changes
local_resource(
    'tests',
    cmd='just test',
    deps=['src', 'tests', 'pyproject.toml'],
    ignore=['**/__pycache__'],
)
