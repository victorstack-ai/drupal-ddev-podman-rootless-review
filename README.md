# DDEV Rootless/Podman Audit

A small CLI that checks your DDEV `global_config.yaml` for settings that matter when using
Podman or Docker rootless, based on the experimental support added in DDEV 1.25.0.

## Why this exists

DDEV 1.25.0 introduced experimental support for Podman and Docker rootless. Podman on macOS
runs inside a VM, which changes how ports and file mounts behave. This tool provides quick
feedback on the DDEV global settings that typically need adjustment for those runtimes.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
ddev-rootless-audit --runtime podman
```

Optional explicit config path:

```bash
ddev-rootless-audit --runtime podman --global-config ~/.ddev/global_config.yaml
```

## Expected settings for Podman on macOS

The DDEV team recommends:

- `no_bind_mounts: true`
- `router_http_port: 8080`
- `router_https_port: 8443`

## References

- [DDEV 1.25.0 Podman + Docker Rootless guide](https://ddev.com/blog/podman-and-docker-rootless)
- [DDEV global configuration directory](https://docs.ddev.com/en/stable/users/usage/architecture/)
- [DDEV router port settings](https://ddev.readthedocs.io/en/stable/users/configuration/config/)

## License

MIT
