from ddev_rootless_audit.audit import audit_config


def test_podman_warns_without_no_bind_mounts_and_ports():
    config = {
        "no_bind_mounts": False,
        "router_http_port": 80,
        "router_https_port": 443,
    }
    report = audit_config(config, "podman")
    messages = [finding.message for finding in report.findings]
    assert "Podman on macOS requires no-bind-mounts mode." in messages
    assert "Podman on macOS needs the router on ports 8080/8443." in messages


def test_podman_ok_with_expected_settings():
    config = {
        "no_bind_mounts": True,
        "router_http_port": 8080,
        "router_https_port": 8443,
    }
    report = audit_config(config, "podman")
    assert report.findings == []


def test_hyphenated_keys_are_supported():
    config = {
        "no-bind-mounts": "true",
        "router-http-port": "8080",
        "router-https-port": "8443",
    }
    report = audit_config(config, "podman")
    assert report.findings == []


def test_docker_rootless_warns_when_no_bind_mounts_missing():
    config = {"no_bind_mounts": False}
    report = audit_config(config, "docker-rootless")
    assert report.findings
    assert report.findings[0].level == "warning"
