---
name: check
description: Runs the project's required checks (Black, pylint, pyrefly, pytest) and fixes what they report. Use before saying any Python change is done, before committing, or when the user asks to check, lint, type-check or test the project.
---

# Check

Runs the four checks that `CODING_STANDARD.md` requires before a change is finished, fixes the
problems they find, and reports the result.

## Steps

1. Use the tools in the project's virtual environment. If `.venv/bin/black` exists, call the
   tools as `.venv/bin/<tool>`; otherwise use the ones on `PATH`. If none are installed, stop
   and tell the user to run the setup steps in `CLAUDE.md`.

2. Run the checks from the repository root, in this order. Run all four even if one fails, so
   the user sees every problem at once.

   ```bash
   black .
   pylint src tests .claude
   pyrefly check
   pytest
   ```

   Read settings from `pyproject.toml`; do not pass a different line length or other flags
   on the command line.

3. Fix what they report:
   - **Black:** it has already reformatted the files. Nothing more to do.
   - **pylint:** fix the code to follow `CODING_STANDARD.md`. Disable a warning only when it is
     wrong for that line, on that line only (`# pylint: disable=<name>`), with a reason when
     the name does not explain it. Never disable a warning for a whole file or in
     `pyproject.toml` to make a check pass.
   - **pyrefly:** fix the types. Do not add `# type: ignore` or loosen annotations to `Any`
     unless the error is a false positive, and say so in a comment.
   - **pytest:** find out whether the code or the test is wrong before changing either. Never
     delete, skip or weaken a test to make it pass. If the test looks wrong, ask the user.
   - Exit status 5 from pytest means no tests were collected. Treat it as passing, but say so
     in the report.

4. After fixing, run all four checks again. Repeat until they pass or only problems you
   cannot fix remain.

## Report

End with a short summary, one line per check: passed, fixed (and what), or still failing (with
the error and why you could not fix it). Mention every warning you disabled and why.
