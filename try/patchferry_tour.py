#!/usr/bin/env python3
"""Five-minute PatchFerry tour: one agent stops mid-task, another picks it up.

Everything happens in a throwaway directory. Nothing touches your repositories,
nothing goes to the network, and the script deletes its directory at the end
(pass --keep to look around afterwards).

    python3 -m pip install patchferry     # or: pipx install patchferry
    python3 try/patchferry_tour.py

Standard library only. Needs Python 3.12+ and Git 2.43+ on PATH.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

GIT = ["git", "-c", "user.name=tour", "-c", "user.email=tour@example.invalid",
       "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", "-c", "core.autocrlf=false"]
TASK = "fix-negative-totals"
BRANCH = "feature/negative-totals"

CALC_BROKEN = '''def total(items):
    return sum(items)
'''
CALC_FIXED = '''def total(items):
    if any(i < 0 for i in items):
        raise ValueError("negative amount")
    return sum(items)
'''
TESTS = '''import unittest
from calculator import total


class Calculator(unittest.TestCase):
    def test_accepts_valid(self):
        self.assertEqual(total([2, 3]), 5)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            total([2, -3])


if __name__ == "__main__":
    unittest.main()
'''


def run(cmd, cwd=None, ok=True):
    # Fixed dates make every commit ID identical on every machine, so your run
    # can be compared line by line with the output in the README.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
               GIT_AUTHOR_DATE="2026-12-19T12:00:00Z", GIT_COMMITTER_DATE="2026-12-19T12:00:00Z")
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if ok and proc.returncode != 0:
        sys.exit(f"command failed ({proc.returncode}): {' '.join(map(str, cmd))}\n"
                 f"{proc.stdout}{proc.stderr}")
    return proc


def git(repo, *args):
    return run([*GIT, *args], cwd=repo).stdout.strip()


def why(proc):
    """PatchFerry's own error message for a rejected command."""
    text = (proc.stderr or proc.stdout).strip().splitlines()
    return text[-1].removeprefix("error: ") if text else f"exit {proc.returncode}"


def say(step, text):
    print(f"[{step}] {text}", flush=True)


def tests(repo):
    """The receiver re-runs the tests itself instead of trusting the report."""
    proc = run([sys.executable, "-B", "-m", "unittest", "-v", "test_calculator"],
               cwd=repo / "app", ok=False)
    out = proc.stderr
    result = {}
    for name, key in (("test_accepts_valid", "accepts-valid"),
                      ("test_rejects_negative", "rejects-negative")):
        line = next((l for l in out.splitlines() if l.startswith(name)), "")
        result[key] = "pass" if line.endswith("ok") else "fail"
    return result


def checkpoint(path, **fields):
    path.write_text(json.dumps({"version": 1, "task": TASK, "branch": BRANCH,
                                "scope": "app", "blockers": [], **fields}, indent=2))
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--patchferry", default="patchferry",
                    help="command that runs PatchFerry (default: patchferry on PATH)")
    ap.add_argument("--keep", action="store_true", help="keep the tour directory")
    args = ap.parse_args()
    pf = args.patchferry.split()
    if shutil.which(pf[0]) is None:
        sys.exit("PatchFerry is not installed. Run: python3 -m pip install patchferry")

    work = Path(tempfile.mkdtemp(prefix="patchferry-tour-"))
    caught = []
    try:
        project, receiver, handoff = work / "project", work / "receiver", work / "handoff"
        handoff.mkdir()
        db = str(handoff / "queue.sqlite")

        # 1. A small project with a bug.
        (project / "app").mkdir(parents=True)
        git(project, "init", "-q")
        (project / ".gitignore").write_text("__pycache__/\n", newline="\n")
        (project / "app" / "calculator.py").write_text(CALC_BROKEN, newline="\n")
        git(project, "add", ".")
        git(project, "commit", "-qm", "calculator")
        base = git(project, "rev-parse", "HEAD")
        git(project, "switch", "-qc", BRANCH)
        (project / "app" / "test_calculator.py").write_text(TESTS, newline="\n")
        git(project, "add", ".")
        git(project, "commit", "-qm", "tests for negative totals (one fails)")
        head = git(project, "rev-parse", "HEAD")
        say(1, f"agent 'claude' wrote a failing test on {BRANCH} at {head[:12]}, then hit its usage limit")

        # 2. A false claim is rejected: the checkpoint names a commit that is not checked out.
        lie = checkpoint(handoff / "lie.json", owner="claude", base=base, head=base,
                         completed=["accepts-valid", "rejects-negative"], pending=[],
                         tests={"accepts-valid": "pass", "rejects-negative": "pass"}, next=None)
        proc = run([*pf, "--repo", str(project), "validate", str(lie)], ok=False)
        assert proc.returncode != 0, "PatchFerry accepted a checkpoint for the wrong commit"
        caught.append(f"done-claim at the wrong commit: {why(proc)}")
        say(2, f"a 'done, all tests pass' checkpoint pointing at the wrong commit: REJECTED ({why(proc)})")

        # 3. The honest checkpoint validates, is registered, and released.
        cp = checkpoint(handoff / "checkpoint.json", owner="claude", base=base, head=head,
                        completed=["accepts-valid"], pending=["rejects-negative"],
                        tests={"accepts-valid": "pass", "rejects-negative": "fail"},
                        next={"kind": "test", "path": "app/test_calculator.py"})
        run([*pf, "--repo", str(project), "validate", str(cp)])
        out = run([*pf, "--repo", str(project), "--db", db, "init", str(cp),
                   "--allow", "claude", "--allow", "codex",
                   "--require", "accepts-valid", "--require", "rejects-negative"]).stdout
        gen = json.loads(out)["generation"]
        gen = json.loads(run([*pf, "--db", db, "interrupt", TASK, "claude", str(gen)]).stdout)["generation"]
        say(3, f"honest checkpoint validated, task registered and released (generation {gen})")

        # 4. A second agent takes over in a fresh checkout and reproduces the failure.
        run([*GIT, "clone", "-q", "--branch", BRANCH, str(project), str(receiver)])
        gen = json.loads(run([*pf, "--repo", str(receiver), "--db", db, "claim", TASK,
                              "codex", str(gen)]).stdout)["generation"]
        brief = json.loads(run([*pf, "--repo", str(receiver), "--db", db, "resume", TASK,
                                "codex", str(gen)]).stdout)
        observed = tests(receiver)
        assert observed == {"accepts-valid": "pass", "rejects-negative": "fail"}, observed
        say(4, f"agent 'codex' claimed it, resumed at {head[:12]}, re-ran the tests: {observed}")

        # 5. The old owner can no longer write.
        proc = run([*pf, "--repo", str(project), "--db", db, "save", TASK, "claude", "1",
                    str(cp)], ok=False)
        assert proc.returncode != 0, "a fenced-out owner was allowed to write"
        caught.append(f"old owner wrote after handing off: {why(proc)}")
        say(5, f"the previous owner tries to write with its old lease: REJECTED ({why(proc)})")

        # 6. 'finish' refuses while a required criterion is still pending.
        proc = run([*pf, "--repo", str(receiver), "--db", db, "finish", TASK, "codex",
                    str(gen), str(checkpoint(handoff / "early.json", owner="codex", base=base,
                    head=head, completed=["accepts-valid"], pending=["rejects-negative"],
                    tests={"accepts-valid": "pass", "rejects-negative": "fail"},
                    next={"kind": "test", "path": "app/test_calculator.py"}))],
                   ok=False)
        assert proc.returncode != 0, "finish accepted pending work"
        caught.append(f"finish with a pending criterion: {why(proc)}")
        say(6, f"'finish' while rejects-negative is still pending: REJECTED ({why(proc)})")

        # 7. Fix, commit, re-run, finish.
        (receiver / "app" / "calculator.py").write_text(CALC_FIXED, newline="\n")
        git(receiver, "commit", "-qam", "reject negative amounts")
        final = git(receiver, "rev-parse", "HEAD")
        observed = tests(receiver)
        assert observed == {"accepts-valid": "pass", "rejects-negative": "pass"}, observed
        done = checkpoint(handoff / "done.json", owner="codex", base=base, head=final,
                          completed=["accepts-valid", "rejects-negative"], pending=[],
                          tests=observed, next=None)
        result = json.loads(run([*pf, "--repo", str(receiver), "--db", db, "finish", TASK,
                                 "codex", str(gen), str(done)]).stdout)
        say(7, f"fixed at {final[:12]}, tests re-run by the receiver, task finished")

        receipt = {
            "task": TASK,
            "status": result.get("status", "done"),
            "generation": result.get("generation"),
            "handed_off": {"from": "claude", "to": "codex", "at": head},
            "finished_at": final,
            "tests_rerun_by_receiver": observed,
            "false_claims_rejected": caught,
            "patchferry": run([*pf, "--version"]).stdout.strip(),
            "git": run(["git", "--version"]).stdout.strip(),
            "python": sys.version.split()[0],
        }
        print("\nReceipt:\n" + json.dumps(receipt, indent=2))
        print("\nPatchFerry records reported results; it does not run your tests. In this tour the"
              "\nreceiver re-ran them. See https://github.com/pedroplmz/patchferry for real use.")
    finally:
        if args.keep:
            print(f"\nTour files kept in {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
