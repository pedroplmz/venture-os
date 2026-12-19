#!/usr/bin/env python3
"""Fail if the README's tour output no longer matches a fresh run of the tour.

Usage: python3 try/patchferry_tour.py | python3 try/check_readme.py
Lines that name the local Git or Python version are ignored.
"""
from pathlib import Path
import sys

IGNORED = ('  "git":', '  "python":')


def lines(text):
    return [l.rstrip() for l in text.strip().splitlines() if not l.startswith(IGNORED)]


readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
start = readme.index("```text\n") + len("```text\n")
expected = lines(readme[start:readme.index("```", start)])
actual = lines(sys.stdin.read().split("\n\nPatchFerry records")[0])
if expected != actual:
    for e, a in zip(expected + [""] * len(actual), actual + [""] * len(expected)):
        if e != a:
            sys.exit(f"README tour output is stale.\n  README: {e}\n  actual: {a}")
print(f"README tour output matches ({len(expected)} lines)")
