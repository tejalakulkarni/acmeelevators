# CLAUDE.md

Acme Elevators is a toy Python project for learning an AI-driven software development
lifecycle. The goal is to build elevator software with AI.

## Layout

- `src/`: application code. Tests import modules from here directly (`pythonpath = ["src"]`).
- `tests/`: pytest tests.
- `CODING_STANDARD.md`: the Python coding standard. It is mandatory; follow it strictly.
- `pyproject.toml`: settings for Black, pylint, pytest and pyrefly.

## Coding standard

All Python you write or edit must follow the standard below. When it and your defaults
disagree, the standard wins.

@CODING_STANDARD.md

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Checks

Run all four before saying a change is done, and fix what they report:

```bash
black .
pylint src tests
pyrefly check
pytest
```

A hook runs Black automatically on every `.py` file Claude edits, so formatting is
usually already correct.

## Workflow

- Never commit to `main` directly. Work on a feature branch and open a pull request into `main`.
- Commit only when asked.
- Add or update tests in `tests/` for every behaviour change.
