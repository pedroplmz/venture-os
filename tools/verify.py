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
import platform
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import time

CHECK = "secret/check.py"


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


def tracked(repo):
    return [f for f in git(repo, "ls-files", "-z").split("\0") if f]


def suites(files):
    return sorted({str(PurePosixPath(f).parent) for f in files
                   if re.fullmatch(r"test_[^/]*\.py", PurePosixPath(f).name)})


def node_tests(files):
    return sorted(f for f in files if re.search(r"\.test\.[cm]js$", f))


def execute(repo, path, argv, timeout):
    start = time.monotonic()
    try:
        proc = subprocess.run(argv, cwd=repo, capture_output=True, text=True, timeout=timeout)
        code, out = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        code, out = None, "timeout"
    result = {"path": path, "command": " ".join([Path(argv[0]).stem] + argv[1:]), "returncode": code,
              "seconds": round(time.monotonic() - start, 2)}
    ran = re.search(r"^Ran (\d+) tests?", out, re.M)
    if ran:
        skipped = re.search(r"skipped=(\d+)", out)
        result.update(tests=int(ran.group(1)), skipped=int(skipped.group(1)) if skipped else 0)
    ok = code == 0 and (not ran or result["tests"] > 0)
    result["status"] = "pass" if ok else "fail"
    if not ok:
        result["tail"] = out.strip().splitlines()[-15:]
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--timeout", type=int, default=600, help="seconds per suite")
    a = p.parse_args()
    repo = Path(git(a.repo, "rev-parse", "--show-toplevel").strip())
    files, py, node = tracked(repo), [sys.executable, "-B"], shutil.which("node")
    results = [execute(repo, d, py + ["-m", "unittest", "discover", "-s", d], a.timeout)
               for d in suites(files)]
    for f in node_tests(files):
        results.append(execute(repo, f, [node, f], a.timeout) if node else
                       {"path": f, "command": "node " + f, "returncode": None,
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
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
