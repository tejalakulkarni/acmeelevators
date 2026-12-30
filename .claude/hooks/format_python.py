#!/usr/bin/env python3
"""Formats a Python file with Black after Claude Code edits it.

Claude Code runs this as a PostToolUse hook for the Edit and Write tools, passing the tool call
as JSON on standard input. Files that do not end in `.py` are ignored. Black comes from the
project's `.venv` when it exists, otherwise from `PATH`, and reads its settings from
`pyproject.toml`.

The hook never blocks Claude: if Black is missing or fails, it reports the problem on standard
error and exits with status 1, which Claude Code shows as a non-blocking error.
"""

import json
import os
import pathlib
import shutil
import subprocess
import sys


def _find_black(project_dir: pathlib.Path) -> str | None:
    """Finds the Black executable to run.

    Args:
        project_dir: The repository root, which may contain a `.venv` with Black installed.

    Returns:
        The path to Black, preferring the project's virtual environment, or `None` if Black is
        not installed anywhere.
    """
    venv_black = project_dir / ".venv" / "bin" / "black"
    if venv_black.is_file():
        return str(venv_black)
    return shutil.which("black")


def main() -> int:
    """Formats the edited file named in the hook input.

    Returns:
        The process exit status: 0 when the file was formatted or needed no action, 1 when
        Black could not be run on it.
    """
    hook_input = json.load(sys.stdin)
    file_path = hook_input.get("tool_input", {}).get("file_path", "")
    if not file_path.endswith(".py"):
        return 0

    project_dir = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
    black = _find_black(project_dir)
    if black is None:
        print("Black is not installed; run: pip install -r requirements-dev.txt", file=sys.stderr)
        return 1

    result = subprocess.run(
        [black, "--quiet", file_path],
        cwd=project_dir,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        print(f"Black failed on {file_path=}: {result.stderr}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
