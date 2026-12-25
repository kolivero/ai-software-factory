# Local development only. `just up` runs this file; the dashboard is at http://localhost:10350.

k8s_yaml(kustomize('deploy/overlays/local'))

# Forwarded to this machine: 7233 for clients, 8233 for the web UI
k8s_resource('temporal', port_forwards=['7233:7233', '8233:8233'])

k8s_resource('postgres')

# Forwarded to this machine: the proxy's API, and its admin page at /ui
k8s_resource('litellm', port_forwards=['4000:4000'], resource_deps=['postgres'])

# Run the tests again whenever the code changes
local_resource(
    'tests',
    cmd='just test',
    deps=['src', 'tests', 'pyproject.toml'],
    ignore=['**/__pycache__'],
)
