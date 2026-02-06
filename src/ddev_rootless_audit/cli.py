from __future__ import annotations

import argparse

from .audit import audit_config
from .config import find_global_config, load_yaml


def _render_report(runtime: str, report) -> str:
    lines = [f"Runtime: {runtime}"]
    if not report.findings:
        lines.append("Status: OK")
        return "\n".join(lines)

    lines.append("Findings:")
    for finding in report.findings:
        line = f"- [{finding.level}] {finding.message}"
        lines.append(line)
        if finding.recommendation:
            lines.append(f"  Recommendation: {finding.recommendation}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit DDEV config for rootless/Podman support.")
    parser.add_argument(
        "--runtime",
        choices=["docker", "docker-rootless", "podman"],
        default="docker",
        help="Target container runtime.",
    )
    parser.add_argument(
        "--global-config",
        dest="global_config",
        help="Path to global_config.yaml (optional).",
    )
    args = parser.parse_args(argv)

    config_source = find_global_config(args.global_config)
    if config_source is None:
        global_config = {}
        config_path = None
    else:
        config_path = config_source.path
        global_config = load_yaml(config_source.path) if config_source.exists else {}

    report = audit_config(global_config, args.runtime)

    if config_path:
        print(f"Global config: {config_path}")
    else:
        print("Global config: not found")
    print(_render_report(args.runtime, report))

    return 1 if report.has_warnings() else 0


if __name__ == "__main__":
    raise SystemExit(main())
