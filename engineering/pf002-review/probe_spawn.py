"""Independent probe: does `relay.py validate` reach any program-spawning Git setting?

Usage: python3 probe_spawn.py <relay.py>. Each case builds a fresh repo with a valid
checkpoint, applies repo-local config, runs validate, and checks a sentinel. A positive
control runs plain git with the same config to show the sentinel can fire.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

RELAY = Path(sys.argv[1]).resolve()
ENV = {"PATH": "/usr/bin:/bin", "HOME": tempfile.mkdtemp(), "GIT_CONFIG_NOSYSTEM": "1"}

def git(repo, *a, **kw):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True,
                          text=True, env=ENV, **kw).stdout.strip()

def setup(root, signed=None):
    repo = root / "w"; repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "s"); git(repo, "config", "user.email", "s@example.invalid")
    (repo / "app").mkdir(); (repo / "app/core.py").write_text("x=1\n")
    (repo / ".gitattributes").write_text("* diff=probe\n")
    git(repo, "add", "."); git(repo, "commit", "-qm", "base"); base = git(repo, "rev-parse", "HEAD")
    git(repo, "switch", "-qc", "feature")
    (repo / "app/test_core.py").write_text("import unittest\n")
    git(repo, "add", "."); git(repo, "commit", "-qm", "partial")
    if signed:  # rewrite HEAD with a signature header of the given kind
        raw = git(repo, "cat-file", "commit", "HEAD")
        hdr, _, msg = raw.partition("\n\n")
        sig = {"gpg": "-----BEGIN PGP SIGNATURE-----\n\n iQEz\n -----END PGP SIGNATURE-----",
               "ssh": "-----BEGIN SSH SIGNATURE-----\n U1NIU0lH\n -----END SSH SIGNATURE-----",
               "x509": "-----BEGIN SIGNED MESSAGE-----\n MIIB\n -----END SIGNED MESSAGE-----"}[signed]
        lines = sig.split("\n")
        body = hdr + "\ngpgsig " + lines[0] + "\n" + "\n".join(" " + l.strip() if i else l
                                                                for i, l in enumerate(lines[1:], 1)) \
            + "\n\n" + msg + "\n"
        new = subprocess.run(["git", "-C", str(repo), "hash-object", "-t", "commit", "-w", "--stdin"],
                             input=body, capture_output=True, text=True, env=ENV, check=True).stdout.strip()
        git(repo, "update-ref", "refs/heads/feature", new)
    head = git(repo, "rev-parse", "HEAD")
    cp = {"version": 1, "task": "probe", "owner": "a", "branch": "feature", "base": base, "head": head,
          "scope": "app", "completed": [], "pending": ["x"], "tests": {"x": "fail"},
          "next": {"kind": "test", "path": "app/test_core.py"}, "blockers": []}
    (root / "cp.json").write_text(json.dumps(cp))
    return repo

def sentinel(root, tag):
    s = root / f"s-{tag}.sh"
    s.write_text(f"#!/bin/sh\necho {tag} >> {root}/ran\ncat >/dev/null 2>&1\nexit 0\n"); s.chmod(0o755)
    return str(s)

CASES = [  # (name, signed, config pairs, positive-control git args)
    ("baseline-unsigned", None, [], None),
    ("baseline-gpg-signed", "gpg", [], None),
    ("gpg.program", "gpg", [("log.showSignature", "true"), ("gpg.program", "S")], ["log", "-1"]),
    ("gpg.ssh.program", "ssh", [("log.showSignature", "true"), ("gpg.format", "ssh"),
                                ("gpg.ssh.program", "S"), ("gpg.ssh.allowedSignersFile", "/dev/null")], ["log", "-1"]),
    ("gpg.x509.program", "x509", [("log.showSignature", "true"), ("gpg.format", "x509"),
                                  ("gpg.x509.program", "S")], ["log", "-1"]),
    ("diff.external", None, [("diff.external", "S")], ["diff", "HEAD~1"]),
    ("textconv", None, [("diff.probe.textconv", "S")], ["log", "-p", "-1"]),
    ("diff.command", None, [("diff.probe.command", "S")], ["diff", "HEAD~1"]),
    ("core.pager", None, [("core.pager", "S")], ["-p", "log", "-1"]),
    ("pager.log", None, [("pager.log", "S"), ("pager.status", "S")], ["log", "-1", "#tty"]),
    ("core.fsmonitor", None, [("core.fsmonitor", "S")], ["status"]),
    ("core.hooksPath", None, [("core.hooksPath", "HOOKS")], None),
    ("core.sshCommand+askPass+credential", None, [("core.sshCommand", "S"), ("core.askPass", "S"),
                                                  ("credential.helper", "!S")], None),
    ("core.alternateRefsCommand", None, [("core.alternateRefsCommand", "S")], None),
    ("include.path->showSignature", "gpg", [("include.path", "INC")], ["log", "-1"]),
]
HOOKS = ["post-index-change", "pre-commit", "post-checkout", "reference-transaction", "fsmonitor-watchman",
         "pre-auto-gc", "post-rewrite", "sendemail-validate", "push-to-checkout", "post-merge"]

failures = 0
for name, signed, pairs, control in CASES:
    root = Path(tempfile.mkdtemp())
    repo = setup(root, signed)
    s = sentinel(root, name.split("+")[0])
    for k, v in pairs:
        if v == "HOOKS":
            hd = root / "hooks"; hd.mkdir()
            for h in HOOKS:
                (hd / h).write_text(Path(s).read_text()); (hd / h).chmod(0o755)
            v = str(hd)
        if v == "INC":
            inc = root / "inc.cfg"
            inc.write_text(f"[log]\n\tshowSignature = true\n[gpg]\n\tprogram = {s}\n"); v = str(inc)
        git(repo, "config", "--local", k, v.replace("S", s) if v in ("S", "!S") else v)
    # also plant the same hooks in .git/hooks for every case
    for h in HOOKS:
        p = repo / ".git/hooks" / h; p.write_text(Path(s).read_text()); p.chmod(0o755)
    r = subprocess.run([sys.executable, "-B", str(RELAY), "--repo", str(repo), "validate", str(root / "cp.json")],
                       capture_output=True, text=True, env=ENV)
    ran = (root / "ran").exists()
    ok_result = r.returncode == 0 and json.loads(r.stdout)["head"] == git(repo, "rev-parse", "HEAD")
    ctl = "-"
    if control:
        (root / "ran").unlink(missing_ok=True)
        argv = ["git", "-C", str(repo), *control]
        if "#tty" in control:
            argv = ["script", "-qec", " ".join(a for a in argv if a != "#tty"), "/dev/null"]
        elif "-p" in control:  # git pages only on a terminal: give it a pseudo-terminal
            argv = ["script", "-qec", " ".join(argv), "/dev/null"]
        subprocess.run(argv, capture_output=True, env=dict(ENV, PAGER="cat"), stdin=subprocess.DEVNULL)
        ctl = "fires" if (root / "ran").exists() else "SILENT"
    bad = ran or not ok_result or ctl == "SILENT"
    failures += bad
    print(f"{'FAIL' if bad else 'ok  '} {name:38} validate_exit={r.returncode} correct_result={ok_result} "
          f"sentinel_ran={ran} positive_control={ctl} {r.stderr.strip()[:80]}")
print("FAILURES", failures)
sys.exit(1 if failures else 0)
