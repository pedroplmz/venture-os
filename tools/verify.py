"""Run every tracked unittest suite and the records check; print one JSON report.

A suite is each tracked directory holding test_*.py files, run with
`python -m unittest discover -s <dir>` from the repository root, as the
project READMEs document. Tracked *.test.cjs and *.test.mjs files run with
`node <file>`; a missing node fails them. Exits 1 if any suite fails, runs zero tests, or none
is found. Standard library only; Python 3.9+.
"""
import argparse
from datetime import datetime, timezone
import json
import os
import platform
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import time

CHECK = "secret/check.py"


UTF8 = {"encoding": "utf-8", "errors": "replace"}
IDENT = re.compile(r"test_\w*\.py", re.ASCII)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", *args],
                          check=True, capture_output=True, **UTF8).stdout


def tracked(repo):
    """Tracked paths as filesystem strings, so they pass to subprocess under any locale."""
    raw = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], check=True,
                         capture_output=True).stdout
    return [os.fsdecode(f) for f in raw.split(b"\0") if f]


def shown(path):
    """Report a path as UTF-8 text whatever the locale used to decode it."""
    return os.fsencode(path).decode("utf-8", "replace")


def suites(files):
    """Test directories, minus packages that an ancestor suite's discover already reaches."""
    dirs = {PurePosixPath(f).parent for f in files if PurePosixPath(f).name.startswith("test_")
            and f.endswith(".py")}
    packages = {PurePosixPath(f).parent for f in files if PurePosixPath(f).name == "__init__.py"}

    def reached(d):
        for parent in d.parents:
            if d not in packages:
                return False
            if parent in dirs:
                return True
            d = parent
        return False
    return sorted(str(d) for d in dirs if not reached(d))


def unloadable(files, suite):
    """test_*.py files unittest discover silently skips because the name is not an identifier."""
    return sorted(f for f in files if f.startswith("" if suite == "." else suite + "/")
                  and PurePosixPath(f).name.startswith("test_") and f.endswith(".py")
                  and not IDENT.fullmatch(PurePosixPath(f).name))


def node_tests(files):
    return sorted(f for f in files if re.search(r"\.test\.[cm]js$", f))


def execute(repo, path, argv, timeout, unittest_suite=False, problems=()):
    start = time.monotonic()
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        proc = subprocess.run(argv, cwd=repo, capture_output=True, timeout=timeout, env=env, **UTF8)
        code, out, err = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired:
        code, out, err = None, "", "timeout"
    result = {"path": shown(path), "command": " ".join([Path(argv[0]).stem] + [shown(x) for x in argv[1:]]),
              "returncode": code, "seconds": round(time.monotonic() - start, 2)}
    ok = code == 0
    if unittest_suite:
        # The runner writes its summary last on stderr; test output cannot follow it.
        tail = err.rstrip().splitlines()[-3:]
        ran = re.fullmatch(r"Ran (\d+) tests? in \S+", tail[0]) if len(tail) == 3 else None
        if ran and re.fullmatch(r"(OK|FAILED|NO TESTS RAN)( \(.*\))?", tail[2]):
            skipped = re.search(r"skipped=(\d+)", tail[2])
            result.update(tests=int(ran.group(1)), skipped=int(skipped.group(1)) if skipped else 0)
            ok = ok and result["tests"] > 0
        else:
            ok = False
    if problems:
        ok = False
        result["unloadable"] = [shown(x) for x in problems]
    result["status"] = "pass" if ok else "fail"
    if not ok:
        result["tail"] = (out + err).strip().splitlines()[-15:]
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--timeout", type=int, default=600, help="seconds per suite")
    a = p.parse_args()
    repo = Path(git(a.repo, "rev-parse", "--show-toplevel").strip())
    files, py, node = tracked(repo), [sys.executable, "-B"], shutil.which("node")
    results = [execute(repo, d, py + ["-m", "unittest", "discover", "-s", d], a.timeout,
                       unittest_suite=True, problems=unloadable(files, d))
               for d in suites(files)]
    for f in node_tests(files):
        results.append(execute(repo, f, [node, f], a.timeout) if node else
                       {"path": shown(f), "command": "node " + shown(f), "returncode": None,
                        "status": "fail", "tail": ["node not on PATH"]})
    if CHECK in files:
        results.append(execute(repo, CHECK, py + [CHECK], a.timeout))
    ok = bool(results) and all(r["status"] == "pass" for r in results)
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    report = {
        "schema": 1,
        "status": "pass" if ok else "fail",
        "revision": git(repo, "rev-parse", "HEAD").strip(),
        "branch": branch,
        "dirty": bool(git(repo, "status", "--porcelain").strip()),
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "git": git(repo, "--version").strip(),
        "platform": platform.platform(),
        "suites": results,
    }
    sys.stdout.buffer.write((json.dumps(report, indent=2) + "\n").encode("utf-8"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
