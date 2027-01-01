import json
import re
import tomllib

from helpers import README, REPOSITORY

TAGGED_VERSION = re.compile(r"\bv(\d+\.\d+\.\d+)")


def test_every_place_that_carries_the_release_version_states_the_package_version():
    """Fail a release that leaves a place at another version, and name that place."""
    project = tomllib.loads((REPOSITORY / "pyproject.toml").read_text())["project"]
    plugin = json.loads((REPOSITORY / ".claude-plugin" / "plugin.json").read_text())
    locked = next(entry for entry in tomllib.loads((REPOSITORY / "uv.lock").read_text())["package"] if entry["name"] == project["name"])

    versions_stated = {
        "plugin.json": {plugin["version"]},
        "uv.lock": {locked["version"]},
        "pyproject.toml Documentation": set(TAGGED_VERSION.findall(project["urls"]["Documentation"])),
        "README.md": set(TAGGED_VERSION.findall(README.read_text())),
    }

    assert versions_stated == dict.fromkeys(versions_stated, {project["version"]})
