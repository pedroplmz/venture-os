# PF002 independent security review (Claude Code cloud session)

Private. Not for the public patchferry repository until the fix and advisory are published.

| Item | Result |
|---|---|
| Candidate | patchferry `release/v0.1.1-gates` @ `5caebead7485257790074a15a75b2cf267e836c8` (also `a030de6`) |
| Unit tests at `a030de6` | 26/26, Linux, Python 3.12.3 and 3.13, Git 2.43.0, stripped env; demo and benchmark exit 0 |
| Signature regression | `test_repo_configured_signature_program_never_runs` fails against the `0add752` `relay.py` and passes on the candidate |
| Repo-config spawn matrix (`probe_spawn.py`) | 15 cases, 0 failures on `5caebea` (`probe-spawn-5caebea-linux.txt`). On `0add752` the gpg, ssh and x509 signing programs and the `include.path` variant ran |
| **PF-SA-002: Git executable resolved from the current directory** | **Open.** Windows (Python 3.12.10 and 3.14.10, Git 2.56.1): a `git.exe` committed to a cloned repo runs when relay is invoked from inside the clone. `NoDefaultCurrentDirectoryInExePath=1` prevents it, and `shutil.which` does not. Linux: same result with an empty or `.` PATH entry; a normal PATH is a clean control. Private Actions run 49587942416 (workflow saved here as `pf-win-exe-probe.yml`) |

Run the matrix: `python3 -I probe_spawn.py <path/to/relay.py>` (Linux, needs `git` and `script`). Exit 0 means no sentinel ran, every validation returned the correct result, and every positive control fired.

## Fix candidate `606a08211f3bd5a003cdf01722cac0b0d73507d3` (private `pf-private/v0.1.1-rc`), 2026-12-15

| Check | Result |
|---|---|
| Unit suite, Linux (Python 3.12.3 and 3.13, Git 2.43.0) | 29/29; demo and benchmark exit 0 |
| Unit suite, Windows (Python 3.12 and 3.14, Git 2.56.1) | OK, 1 skipped: the end-to-end committed-git test is POSIX-only |
| `probe_spawn.py` | 0 failures |
| Linux, committed `git` in a clone, run from inside it | `''` and `.` PATH entries: RAN on `5caebea`, absent on `606a082`. A normal PATH and a relative `sub` entry: absent on both |
| Windows, committed `git.exe` in a clone (private run 49599236757) | A, cwd = clone: RAN on `5caebea`, absent on `606a082`. B, clean control: absent on both |
| **Remaining gap** | An absolute PATH entry that points at the checkout (directly or through a symlink) still runs the committed `git` on Linux and Windows. SECURITY.md's "never run" overstates the fix |
| Test quality | The POSIX end-to-end test discards the validate result (only checks the sentinel); duplicate `import os` |

## Fix candidate `21d0058a69bb41c25525fa148a0af588ad788c09`, 2026-12-15

Linux: 29/29 (3.12.3, 3.13), demo and benchmark exit 0, spawn matrix 0 failures. A committed `git` doesn't run via `''`, `.`, an absolute entry equal to the clone, a symlink to the clone, or `--repo` from a parent directory. **Regression:** with cwd=`/`, cwd=`~` (Git only in `~/.local/bin`) or cwd=`/usr`, a normal PATH gives `Git not found in a trusted absolute PATH entry`, because every entry under cwd is skipped. Windows not run on this SHA; the probe now includes junction (E) and `cwd=C:\` availability (F) cases for the next one. PR #31 comment 7743405029.

## Fix `0149e6875d89549bb7660eec5e5e70b855aa1f78` and `6090dbd` (written by this session at Pedro's instruction; not independent review)

Windows probe (private run 49613216826, Python 3.12 and 3.14): A, D and E (cwd = clone, absolute entry = clone, junction → clone) ran on `5caebea` and are absent on `0149e68`. B is a clean control. F (cwd=`C:\`, normal PATH) reaches real Git. Linux: 31/31 on 3.12/3.13, spawn matrix 0 failures, the committed-git cases are absent, and cwd=`/`, `~` with Git only in `~/.local/bin`, and `/usr` all reach real Git. The macOS test failure (`sh` not on the narrowed PATH, present since `2e855af`) is fixed in `6090dbd`.
