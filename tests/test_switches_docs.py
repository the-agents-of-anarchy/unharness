import pytest
from helpers import README, REPOSITORY
from unharness.switches import newest_version, shipped_switches, strip_table

SCHEMA = REPOSITORY / "SCHEMA.md"
OPENING_MARKER = "<!-- switches -->"
CLOSING_MARKER = "<!-- /switches -->"
TABLE_POINTER = "strip table in the Unharness section of"


def between_markers(text: str) -> tuple[str, str]:
    """Return the table the markers enclose and the text after the closing marker."""
    before, rest = text.split(f"{OPENING_MARKER}\n")
    table, after = rest.split(f"\n{CLOSING_MARKER}\n")
    return table, after


def test_the_readme_table_between_the_markers_equals_the_output_of_the_switches_verb():
    table, _ = between_markers(README.read_text())

    assert table == strip_table(shipped_switches())


def test_the_sentence_above_the_markers_names_the_system_prompt_flag():
    above = README.read_text().split(OPENING_MARKER)[0].rstrip().splitlines()[-1]

    assert "`--system-prompt-file`" in above


def test_the_paragraph_below_the_markers_names_no_switch_and_defines_the_table_words():
    _, after = between_markers(README.read_text())
    paragraph = after.lstrip().split("\n\n")[0]

    assert not [switch.name for switch in shipped_switches() if switch.name in paragraph]
    assert all(word in paragraph for word in ("stripped", "set", "undocumented", "a release may drop"))


def test_the_schema_points_at_the_table_and_names_no_variable():
    text = SCHEMA.read_text()

    assert TABLE_POINTER in text
    assert not [switch.name for switch in shipped_switches() if switch.name.startswith("CLAUDE_CODE_") and switch.name in text]


@pytest.mark.parametrize("verb", ["launch", "doctor"])
def test_the_readme_lists_claude_version_in_the_synopsis_of_launch_and_doctor(verb):
    synopsis = next(line for line in README.read_text().splitlines() if line.startswith(f"- `unharness {verb} "))

    assert "[--claude-version X.Y.Z]" in synopsis


def test_the_readme_states_how_launch_picks_the_version_and_what_it_falls_back_to():
    text = " ".join(README.read_text().split())

    for statement in (
        "ARGS... --version", "`$SHELL -ic`", "nearest registry version below", "oldest registry version", "newest registry version",
        "is not in the switch registry", "printed no version",
    ):
        assert statement in text, statement


def test_the_readme_describes_the_switch_lines_of_doctor():
    text = " ".join(README.read_text().split())

    for statement in ("`switch registry`", "`switch <kind> <name>`", "never FAIL", "`--claude-version X.Y.Z` replaces the detected version"):
        assert statement in text, statement
    assert "tested range" not in text


def test_the_schema_points_at_the_readme_for_the_version_rule():
    text = " ".join(SCHEMA.read_text().split())

    assert "`--claude-version X.Y.Z`" in text and "picks the entries verified at one registry version" in text


COMPACTION_PARAGRAPH = (
    "**Compaction.** Without `--autocompact`, launch turns automatic and idle compaction off, and it sets `DISABLE_AUTO_COMPACT=1`,"
    " so that no settings source, a policy file included, turns automatic compaction back on through `autoCompactEnabled`;"
    " `--autocompact` passes `0` for the variable. A `--settings` of the launcher's own that sets `autoCompactEnabled` true no longer"
    " turns compaction on either, though launch leaves its own value of that setting out; `--autocompact` does."
    " `--autocompact 500k` turns automatic compaction on and sets the window to 500000 tokens; `500`"
    " means the same, and the size runs from 100k to 1000k. Claude Code compacts when the conversation reaches the window less the"
    " room it keeps for the summary, not at the window itself. Claude Code's settings schema at 2.1.355 says that `idleCompaction`"
    " defaults to true and that `false` stops Claude Code from compacting a long conversation while the session is idle, or before"
    " the first message of a resumed conversation whose prompt cache has expired. `--autocompact` passes `true`, the default, for `idleCompaction`. The code"
    " of 2.1.309 also read a server flag for the mode; no check at 2.1.355 has shown idle compaction to run, or the flag to hold it"
    " off."
)


def test_the_readme_lists_autocompact_in_the_synopsis_of_launch():
    synopsis = next(line for line in README.read_text().splitlines() if line.startswith("- `unharness launch "))

    assert "[--no-hooks] [--autocompact SIZE] [--claude-version X.Y.Z]" in synopsis


def test_the_compaction_paragraph_follows_the_version_paragraph():
    paragraphs = README.read_text().split("\n\n")
    version = next(index for index, paragraph in enumerate(paragraphs) if paragraph.startswith("**Version.**"))

    assert paragraphs[version + 1] == COMPACTION_PARAGRAPH


def test_the_paragraph_below_the_markers_says_what_passes_means():
    _, after = between_markers(README.read_text())

    assert "`passes` gives the value a valued option sends in place of the default." in after.lstrip().split("\n\n")[0]


def test_the_doctor_excerpt_counts_the_shipped_switches():
    assert f"OK switch registry: newest {newest_version(shipped_switches())}; {len(shipped_switches())} switches" in README.read_text()
