# Contributing

## The suite

Run from the repository root:

```
uv run pytest -q
python3 -I .claude/skills/sweep-switches/test_sweep.py
python3 -I .claude/skills/sweep-switches/test_confirm.py
```

## A release

Main moves at a release alone, since whoever installs the plugin gets main.

1. Raise the version in `.claude-plugin/plugin.json`, `pyproject.toml`, `uv.lock`, and every `v<version>` tag that a document names.
2. Run `uv lock --check`.
3. Run the suite.
4. Run `claude plugin validate .`.
5. Commit `chore(release): <version>`.
6. Move main to that commit.
7. Push the tag `v<version>`, which publishes the package to PyPI.
8. Look at the publish run.
9. Fetch the package once: `uvx unharness@<version> switches`.
