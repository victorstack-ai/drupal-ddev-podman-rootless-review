from ddev_rootless_audit.config import find_global_config, load_yaml


def test_find_global_config_prefers_explicit_path(tmp_path):
    config_file = tmp_path / "global_config.yaml"
    config_file.write_text("no_bind_mounts: true\n", encoding="utf-8")
    result = find_global_config(str(config_file))
    assert result is not None
    assert result.path == config_file
    assert result.exists is True


def test_load_yaml_handles_missing_file(tmp_path):
    missing = tmp_path / "nope.yaml"
    assert load_yaml(missing) == {}


def test_load_yaml_handles_non_mapping(tmp_path):
    data_file = tmp_path / "value.yaml"
    data_file.write_text("- 1\n- 2\n", encoding="utf-8")
    assert load_yaml(data_file) == {}
