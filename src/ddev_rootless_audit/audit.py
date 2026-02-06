from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .config import get_config_value


@dataclass(frozen=True)
class AuditFinding:
    level: str
    message: str
    recommendation: str | None = None


@dataclass(frozen=True)
class AuditReport:
    runtime: str
    findings: list[AuditFinding] = field(default_factory=list)

    def has_warnings(self) -> bool:
        return any(finding.level == "warning" for finding in self.findings)


def _bool_value(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "1", "yes", "on"}:
            return True
        if lowered in {"false", "0", "no", "off"}:
            return False
    return None


def _router_ports(config: dict[str, Any]) -> tuple[int | None, int | None]:
    http_port = get_config_value(config, "router_http_port", "router-http-port")
    https_port = get_config_value(config, "router_https_port", "router-https-port")
    try:
        http_port = int(http_port) if http_port is not None else None
    except (TypeError, ValueError):
        http_port = None
    try:
        https_port = int(https_port) if https_port is not None else None
    except (TypeError, ValueError):
        https_port = None
    return http_port, https_port


def audit_config(global_config: dict[str, Any], runtime: str) -> AuditReport:
    findings: list[AuditFinding] = []
    runtime = runtime.lower().strip()

    no_bind_mounts_value = get_config_value(global_config, "no_bind_mounts", "no-bind-mounts")
    no_bind_mounts = _bool_value(no_bind_mounts_value)

    http_port, https_port = _router_ports(global_config)

    if runtime == "podman":
        if no_bind_mounts is not True:
            findings.append(
                AuditFinding(
                    level="warning",
                    message="Podman on macOS requires no-bind-mounts mode.",
                    recommendation=(
                        "Set `no_bind_mounts: true` in your DDEV global_config.yaml."
                    ),
                )
            )
        if http_port != 8080 or https_port != 8443:
            findings.append(
                AuditFinding(
                    level="warning",
                    message="Podman on macOS needs the router on ports 8080/8443.",
                    recommendation=(
                        "Set `router_http_port: 8080` and `router_https_port: 8443` "
                        "in global_config.yaml."
                    ),
                )
            )
    elif runtime == "docker-rootless":
        if no_bind_mounts is not True:
            findings.append(
                AuditFinding(
                    level="warning",
                    message="Docker rootless works best with no-bind-mounts mode.",
                    recommendation=(
                        "Set `no_bind_mounts: true` in global_config.yaml if you see "
                        "volume or permission issues."
                    ),
                )
            )
    elif runtime != "docker":
        findings.append(
            AuditFinding(
                level="warning",
                message=f"Unknown runtime '{runtime}'.",
                recommendation="Use one of: docker, docker-rootless, podman.",
            )
        )

    return AuditReport(runtime=runtime, findings=findings)
