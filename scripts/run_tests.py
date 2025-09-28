#!/usr/bin/env python3
"""Utility script that orchestrates the available automated tests.

The project mixes Django's built-in test runner with standalone ``unittest``
modules.  Running all the commands by hand is repetitive, so this script offers
an ergonomic entry point that can execute either subset or all suites at once.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Iterable, List


def _run_command(command: List[str], description: str) -> int:
    """Run *command* and mirror its output, returning the exit code.

    Each step prints a readable prefix before delegating to ``subprocess.run``.
    We avoid ``check=True`` so that we can execute multiple commands and report
    their combined status to the caller.
    """

    print(f"\n▶ {description}\n$ {' '.join(command)}")
    result = subprocess.run(command, cwd=str(_project_root()))
    return result.returncode


def _project_root() -> Path:
    """Return the repository root regardless of the invocation directory."""

    return Path(__file__).resolve().parents[1]


def _build_commands(suite: str) -> Iterable[tuple[str, List[str]]]:
    """Yield the commands that match the requested *suite* option."""

    python_executable = sys.executable
    if suite in {"django", "all"}:
        yield (
            "Django test suite",
            [python_executable, "manage.py", "test"],
        )
    if suite in {"unit", "all"}:
        yield (
            "Standalone unit tests",
            [python_executable, "-m", "unittest", "discover", "tests"],
        )


def main(argv: list[str] | None = None) -> int:
    """Entrypoint that parses CLI flags and executes the desired commands."""

    parser = argparse.ArgumentParser(description="Run project test suites")
    parser.add_argument(
        "--suite",
        choices=["django", "unit", "all"],
        default="all",
        help="Select which group of tests to execute",
    )
    args = parser.parse_args(argv)

    exit_code = 0
    for description, command in _build_commands(args.suite):
        exit_code |= _run_command(command, description)

    return exit_code


if __name__ == "__main__":  # pragma: no cover - manual execution helper
    sys.exit(main())
