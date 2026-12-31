import tomllib
from pathlib import Path


def test_config_is_valid_toml():
    path = Path(__file__).parents[2] / "config.toml"
    config = tomllib.loads(path.read_text(encoding="utf-8"))
    assert config["shortcuts"]["listen"] != config["shortcuts"]["type"]
    assert "{query}" in config["browser"]["search_url"]
