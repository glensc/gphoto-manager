# Contributing Guide

## Development setup

Requirements: Python 3.12 or newer.

Create a virtual environment and install the project in editable mode, so
changes under `src/` take effect without reinstalling:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

Notes:

- `.envrc` uses [direnv] (`layout python3`). direnv creates and activates its own
  environment under `.direnv`, not `.venv`. If you use direnv, allow it with
  `direnv allow`, then run `pip install -e .` in the activated environment.
  Put local overrides in `.envrc.local`.
- The project also has a `Pipfile`. `pipenv install` installs the same runtime
  dependencies from `Pipfile.lock`.

## Dependencies

Runtime dependencies are declared in two places and must stay in sync:

- `pyproject.toml` under `[project] dependencies`
- `Pipfile` under `[packages]`

Dev tools (ruff, pre-commit) are not in the lockfile. Install them into your
environment separately, for example `pip install ruff==0.9.7 pre-commit`.

## Git: setup pre-commit

For convenience this project uses [pre-commit] hooks:

```
brew install pre-commit
pre-commit install
```

It's usually a good idea to run the hooks against all of the files when adding
new hooks (usually pre-commit will only run on the changed files during git
hooks):

```
pre-commit run --all-files
```

Hooks may rewrite files (ruff `--fix`, the formatter). If a run fails, check
`git diff` before committing.

You can update your hooks to the latest version automatically by running
`pre-commit autoupdate`. By default, this will bring the hooks to the latest
tag on the default branch.

[pre-commit]: https://pre-commit.com/
[direnv]: https://direnv.net/
