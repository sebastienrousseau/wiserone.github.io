#!/usr/bin/env python3
"""Hold the build tools to the complexity ceilings, against a baseline.

Ceilings (AGENTS.md section 0): cyclomatic complexity 10 per function,
60 lines per function, 500 lines per file. Cyclomatic complexity comes
from ruff's mccabe rule (C901); lengths come from the AST.

Functions already over a ceiling are listed in
tools/complexity-baseline.json with their current value. The check
fails when a new offender appears or a listed one gets worse, and
reports a listed one that improved so the baseline can be lowered.

Usage: check_complexity.py [--update]
  --update  rewrite the baseline from the current tree; use it only to
            record an improvement, never to absorb a regression.
"""

from __future__ import annotations

import ast
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASELINE = ROOT / "tools" / "complexity-baseline.json"
CYCLOMATIC, FUNCTION_LINES, FILE_LINES = 10, 60, 500
TOO_COMPLEX = re.compile(r"`(?P<name>[^`]+)` is too complex \((?P<value>\d+) >")


def cyclomatic(paths: list[pathlib.Path]) -> dict[str, int]:
    """Functions over the cyclomatic ceiling, by `file:function:cyclomatic`."""
    proc = subprocess.run(
        [
            "ruff",
            "check",
            "--no-cache",
            "--select",
            "C901",
            "--config",
            f"lint.mccabe.max-complexity={CYCLOMATIC}",
            "--output-format",
            "json",
            *map(str, paths),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    found = {}
    for item in json.loads(proc.stdout or "[]"):
        match = TOO_COMPLEX.search(item["message"])
        if match:
            rel = pathlib.Path(item["filename"]).resolve().relative_to(ROOT)
            found[f"{rel}:{match['name']}:cyclomatic"] = int(match["value"])
    return found


def lengths(path: pathlib.Path) -> dict[str, int]:
    """Functions and files over the line ceilings."""
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    found = {}
    total = len(text.splitlines())
    if total > FILE_LINES:
        found[f"{rel}::file-lines"] = total
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            span = node.end_lineno - node.lineno + 1
            if span > FUNCTION_LINES:
                found[f"{rel}:{node.name}:function-lines"] = span
    return found


def measure() -> dict[str, int]:
    paths = sorted((ROOT / "tools").glob("*.py"))
    found = cyclomatic(paths)
    for path in paths:
        found.update(lengths(path))
    return dict(sorted(found.items()))


def compare(current: dict[str, int], baseline: dict[str, int]) -> int:
    failures = 0
    for key, value in current.items():
        allowed = baseline.get(key)
        if allowed is None:
            print(f"NEW  {key} = {value}")
            failures += 1
        elif value > allowed:
            print(f"WORSE {key} = {value} (baseline {allowed})")
            failures += 1
        elif value < allowed:
            print(f"better {key} = {value} (baseline {allowed}); lower it")
    for key in baseline.keys() - current.keys():
        print(f"fixed {key}; remove it from the baseline")
    return failures


def main(argv: list[str]) -> int:
    current = measure()
    if argv[1:] == ["--update"]:
        BASELINE.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
        print(f"baseline: {len(current)} offender(s) recorded")
        return 0
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    failures = compare(current, baseline)
    print(f"complexity: {len(current)} offender(s), {failures} over the baseline")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
