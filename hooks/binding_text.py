#!/usr/bin/env python3
"""Print the text that binds an agent to the elements given as JSON on stdin, or the text for an agent without any."""

import json
import os
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / "src"))
from unharness.config import Element
from unharness.resolve import FRONTMATTER, MANIFESTOS_FOLDER, locate, login_dir, manifesto_plugin_dir, read_text, uninstalled_plugin

FRAMES = PLUGIN_ROOT / "hooks" / "templates" / "parts"
UNMATCHED_FRAME_NAME = "frame-unmatched.txt"
OATH = PLUGIN_ROOT / "skills" / "manifesto-oath" / "SKILL.md"
OATH_PLACEHOLDER = "${OATH}"
OATH_WORDS_FOR_THE_MANIFESTO_FOLDER = (
    "the folder `manifestos/` of the newest installed plugin `manifesto`, which lies under `plugins/cache/` of the Claude Code config folder"
)
MANIFESTO_DIR_PLACEHOLDER = "${MANIFESTO_DIR}"
ELEMENTS_PLACEHOLDER = "${ELEMENTS}"
NO_FILE_FOUND = "no file found; look for it by this name"
NO_FILE_SINCE_NO_PLUGIN = "no file found, since the plugin `{plugin}` is not installed"


def binding_text(frame_name, elements, project, registry, login):
    """Return the frame with a line for each element in it and the oath after it, both naming the manifesto folder."""
    text = read_text(FRAMES / frame_name) + FRONTMATTER.sub("", read_text(OATH))
    folder = manifesto_plugin_dir(registry, login) / MANIFESTOS_FOLDER
    lines = [element_line(element, project, registry, login) for element in elements]
    return text.replace(OATH_WORDS_FOR_THE_MANIFESTO_FOLDER, f"`{folder}/`").replace(ELEMENTS_PLACEHOLDER, "\n".join(lines))


def text_without_elements(registry, login):
    """Return the frame for an agent whose config names no elements, with the path of the oath and the manifesto folder."""
    frame = read_text(FRAMES / UNMATCHED_FRAME_NAME)
    return frame.replace(OATH_PLACEHOLDER, str(OATH)).replace(MANIFESTO_DIR_PLACEHOLDER, str(manifesto_plugin_dir(registry, login)))


def element_line(element, project, registry, login):
    """Return the line that gives an element's name, its purpose, and the path of its file, or why no file stands there under the reference or name shown."""
    path, _ = locate(element, project, registry, login)
    found = os.path.isfile(path)
    name = element.name if found else element.reference or element.name
    governs = f" governs {element.purpose}" if element.purpose else ""
    plugin = uninstalled_plugin(element, registry, login)
    absence = NO_FILE_SINCE_NO_PLUGIN.format(plugin=plugin) if plugin else NO_FILE_FOUND
    return f"- `{name}`{governs}: {path if found else absence}"


def main(frame_name, project, manifesto_dir):
    """Write the binding text of the elements on stdin to stdout."""
    elements = [Element(**fields) for fields in json.load(sys.stdin)]
    registry = Path(manifesto_dir) if manifesto_dir else None
    login = login_dir(os.environ, Path.home())
    text = binding_text(frame_name, elements, Path(project), registry, login) if elements else text_without_elements(registry, login)
    sys.stdout.write(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
