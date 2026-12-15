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
