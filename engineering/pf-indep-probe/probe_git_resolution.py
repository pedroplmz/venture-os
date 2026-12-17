"""Independent PF-SA-002 probe: does PatchFerry ever run a `git` that lives in the checkout or cwd?

Usage: python -I probe_git_resolution.py LABEL EXPECT FAKE_GIT -- CMD...
  EXPECT  fixed | vulnerable   (vulnerable = baseline must reproduce at least once)
  FAKE_GIT  a program that appends to $PROBE_SENTINEL / the file named next to it and exits 1
  CMD     command that runs PatchFerry (e.g. python -B relay.py, or the installed patchferry)
Exit 0 only if every assertion holds.
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

label, expect, fake = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve()
cmd = sys.argv[sys.argv.index("--") + 1:]
WIN = os.name == "nt"
GITNAME = "git.exe" if WIN else "git"
REAL_PATH = os.environ["PATH"]
real_git = shutil.which("git")
tmp = Path(tempfile.mkdtemp()).resolve()
sentinel = Path(os.environ["PROBE_SENTINEL"]).resolve()
checkpoint = tmp / "checkpoint.json"
checkpoint.write_text(json.dumps({"version": 1, "task": "probe", "owner": "a", "branch": "feature/x",
    "base": "0" * 40, "head": "1" * 40, "scope": "app", "completed": [], "pending": ["t"],
    "tests": {"t": "fail"}, "next": {"kind": "edit", "path": "app/x.py"}, "blockers": []}))

def g(*a, cwd=None):
    subprocess.run([real_git, *a], cwd=cwd, check=True, capture_output=True)

origin = tmp / "origin"; origin.mkdir()
g("init", "-q", "-b", "feature/x", cwd=origin)
g("config", "user.name", "p", cwd=origin); g("config", "user.email", "p@example.invalid", cwd=origin)
for d in ("", "sub"):
    (origin / d).mkdir(exist_ok=True); shutil.copy2(fake, origin / d / GITNAME)
g("add", "-A", cwd=origin); g("commit", "-qm", "fixture", cwd=origin)
victim = tmp / "victim"; g("clone", "-q", str(origin), str(victim))
assert (victim / GITNAME).is_file() and (victim / "sub" / GITNAME).is_file()
link = tmp / "link"
if WIN:
    subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(victim)], check=True, capture_output=True)
else:
    link.symlink_to(victim, target_is_directory=True)
fakebin = tmp / "fakebin"; fakebin.mkdir(); shutil.copy2(fake, fakebin / GITNAME)
root = Path(os.path.abspath(os.sep))

def run(cwd, path, repo=None):
    sentinel.unlink(missing_ok=True)
    args = [*cmd, *(["--repo", str(repo)] if repo else []), "validate", str(checkpoint)]
    p = subprocess.run(args, cwd=cwd, env=dict(os.environ, PATH=path), capture_output=True, text=True, timeout=60)
    return sentinel.exists(), p.returncode, (p.stdout + p.stderr).strip().replace("\n", " ")[:160]

cases = [  # id, description, cwd, PATH, --repo, must_reach_git
    ("A",  "cwd=clone, default --repo",             victim,         REAL_PATH, None, False),
    ("A0", "cwd=clone, empty PATH entry first",     victim,         os.pathsep + REAL_PATH, None, False),
    ("A1", "cwd=clone, '.' PATH entry first",       victim,         "." + os.pathsep + REAL_PATH, None, False),
    ("A2", "cwd=clone/sub, default --repo",         victim / "sub", REAL_PATH, None, False),
    ("C",  "PATH entry = clone/sub, cwd outside",   tmp,            f"{victim/'sub'}{os.pathsep}{REAL_PATH}", victim, True),
    ("D",  "PATH entry = clone, cwd=clone",         victim,         f"{victim}{os.pathsep}{REAL_PATH}", None, False),
    ("D2", "PATH entry = clone, cwd outside",       tmp,            f"{victim}{os.pathsep}{REAL_PATH}", victim, True),
    ("E",  "PATH entry = link->clone, cwd outside", tmp,            f"{link}{os.pathsep}{REAL_PATH}", victim, True),
    ("E2", "PATH entry = link->clone, cwd=clone",   victim,         f"{link}{os.pathsep}{REAL_PATH}", None, False),
    ("B",  "control: cwd outside, normal PATH",     tmp,            REAL_PATH, victim, True),
    ("F",  "availability: cwd=filesystem root",     root,           REAL_PATH, victim, True),
]
failures, ran_any, results = [], False, []
for cid, desc, cwd, path, repo, reach in cases:
    ran, code, out = run(cwd, path, repo)
    ran_any |= ran
    reached = "missing base revision" in out
    results.append({"case": cid, "desc": desc, "sentinel_ran": ran, "exit": code, "reached_real_git": reached, "out": out})
    if expect == "fixed":
        if ran: failures.append(f"{cid}: committed git ran")
        if reach and not reached: failures.append(f"{cid}: real git not reached ({out})")
# positive control: the harness detects a fake git that is legitimately first on PATH
ran, code, out = run(tmp, f"{fakebin}{os.pathsep}{REAL_PATH}", victim)
results.append({"case": "P", "desc": "positive control: fake git first in a trusted PATH entry", "sentinel_ran": ran, "exit": code, "out": out})
if not ran: failures.append("P: positive control did not fire; probe cannot detect execution")
if expect == "vulnerable" and not ran_any: failures.append("baseline: no case reproduced on the vulnerable revision")
for r in results:
    print(f"RESULT {label} | {r['case']:2} | {r['desc']:42} | ran={r['sentinel_ran']!s:5} exit={r['exit']} reached={r.get('reached_real_git','-')}")
print(json.dumps({"label": label, "expect": expect, "platform": sys.platform, "python": sys.version.split()[0],
                  "git": subprocess.run([real_git, "--version"], capture_output=True, text=True).stdout.strip(),
                  "failures": failures}))
sys.exit(1 if failures else 0)
