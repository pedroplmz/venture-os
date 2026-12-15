# C001 · Engineering Acceleration Cycle 1 (Claude)

Date: 2026-12-15 (UTC). Owner: Claude Code, branch `claude/tender-hamilton-j05dlp`, base `main` @ `60f4af2`. Read-only on every other branch. No merges, publication, outreach or spending.

## 1. Reconciliation (observed, not reported)

Every open-branch head below was checked out with `git worktree add --detach` and run through `tools/verify.py` (Linux, Python 3.13.18, Git 2.43.0). All passed.

| Workstream | Branch / PR | Head | Tests observed | State |
|---|---|---|---|---|
| Venture OS main | `main` | `60f4af2` | 16 + records check | Pass. No CI workflow exists; 0 Actions runs ever. |
| Ledgerdesk (P003) | PR #18 `prototype/p003-investigation-workspace` | `d1b2a29` | 63 | Pass. Base of a 4-PR stack. |
| Ledgerdesk first run | PR #23 `demo/ledgerdesk-first-run` → #18 | `0a7d41f` | 63 | Pass. |
| Ledgerdesk Windows | PR #27 `local/ld-windows` → #23 | `550c1ac` | 64 (1 skip, Windows-only) | Pass. PR body reports 45 on Windows; Linux count is 64 across all suites / 48 in P003. Not reconciled. |
| Ledgerdesk report | PR #28 `local/ld-report` → #27 | `e8cdf91` | 64 + `report.test.cjs` | Pass incl. Node test. |
| I001 Agent Relay | PR #22 `research/i001-agent-relay` | `a5bc367` | 26 (10 relay) | Pass. |
| I001 Windows | PR #24 `local/i001-windows-recovery` | `1d61faa` | 27 (11 relay) | Pass. |
| OSS001 ledger | `ecosystem/oss001-adoption-ledger` (no PR) | `d1297ca` | 16 | Pass. `traffic_snapshot.py` has no tests. |
| Discovery portfolio | PRs #2, #7, #12, #13, #14 | not run | — | Research branches, not engineering. |
| PatchFerry | public repo `main` / tag `v0.1.0` | `0add752` | 20 + demo + benchmark | See §3. |
| PatchFerry 0.2 RC | reported at `fc70dabe5acd…` | **not found** | — | GitHub returns 422 for that SHA in both repos. Exists only in Codex's task. |
| R002 replay | — | **not found** | — | Mentioned only in OSS001 prose. No code in any branch. |
| Muse reproducibility checker | — | **not found** | — | Not in any branch; could not be reused. |

Active writers: Codex owns the PatchFerry RC and the Ledgerdesk/I001 PR stacks; Dot owns the OSS001 ledger. None were modified.

## 2. Claude Code integration

`CLAUDE.md` imports `AGENTS.md`, `secret/STATE.md` and `secret/BACKLOG.md` with `@` references (no copied rules) and defines a session-start and checkpoint procedure. Mechanisms assessed:

- **Worktrees**: adopted. They were needed to review 9 branch heads without touching other writers' branches.
- **Subagents**: used once, as a bounded independent reviewer of `tools/verify.py`.
- **Hooks**: not adopted. Context loading is solved by CLAUDE.md imports. A hook that runs the gate before push would slow every push with no failure observed yet.
- **Skills**: not adopted. `.agents/skills/` already holds the discovery skills for Codex; no measured need to mirror them into `.claude/skills/`.

## 3. PatchFerry independent review

The highest-priority candidate (0.2 RC, `fc70dabe…`) is **not reviewable**: it isn't pushed anywhere this session can reach. I reviewed the published `v0.1.0` instead, from the codeload tarball (`sha256 19be90f44c9457cf101b971f7992751d20ec693e2fb3b836a4e29562b00890b9`).

| Check | Result |
|---|---|
| `python -B -m unittest` on 3.12 / 3.13 | 20/20 pass |
| `demo.py` on 3.12 / 3.13 | Pass; prints the README JSON |
| `benchmark.py` on 3.12 | relay 10/10 on every measure; strong manual 10/10 except stale writes; ordinary manual 0/10 on revision and criteria. Matches BENCHMARKS.md. |
| README "Use in a project" by hand, fresh repo | validate → init → interrupt → inspect → claim → resume all succeeded. A stale save by the old owner was rejected (`stale lease generation`). Wrong-branch and missing-test-file mistakes gave clear one-line errors. |
| Python 3.11 (below the documented 3.12) | 12/20 fail with a raw `AttributeError: 'PosixPath' object has no attribute 'is_junction'`. `--help` works, so the CLI starts and then crashes. |

**Release blockers for v0.1.0: none** on Linux with the documented prerequisites. Non-blocking findings for Codex:

1. On Python below 3.12, users see a traceback instead of a version message (`relay.py:129`, `Path.is_junction` was added in 3.12). Debian 12 and Ubuntu 22.04 ship older Pythons. Fix: check the version at startup and exit with `requires Python 3.12+`.
2. `demo.py` adds unittest runner output (`.`, `Ran 1 test`, `OK`) after the JSON. The README shows only the JSON.
3. The release has no attached assets or checksums. The tarball hash above is the only record.

Windows and macOS were not tested here.

## 4. Organizational improvement: `tools/verify.py`

Problem measured during reconciliation: the repo has no automated gate (0 workflows, 0 runs), and its suites live in five places. Each needs `-s <dir>`; P003 also has a Node test. Handoff reports quote test counts that nobody can replay at a pinned revision. Muse's checker isn't in the repo. The new gate reuses the existing suites and `secret/check.py` and adds no framework.

- One stdlib file. Discovers tracked suites, so no per-branch manifest edits collide with active writers.
- Fails on any failing suite, a zero-test suite (Python 3.11's unittest exits 0 there), no suites found, or `node` missing for a Node test.
- Its JSON (revision, dirty, Python/Git/platform, per-suite command and counts) is the "exact tests and results" field of the Dot → Codex handoff.
- Tests: 12 behavioral tests against temporary Git repos. Each was seen failing first, and the zero-test guard was checked by a deliberate mutation. They pass on 3.11, 3.12 and 3.13. The source parses as Python 3.9 syntax, but 3.9 was not run.
- Independent review: a separate reviewer agent confirmed four false-green cases and one crash in `a512f03`. All five are fixed with regression tests: files named `test_*.py` that unittest silently skips (e.g. `test_b-c.py`); a suite with no unittest summary counted as passed; a `Ran N tests` line printed by a test overriding the real count; nested package suites running twice; and non-UTF-8 locale crashes. Still open: package test directories that use relative imports always fail (no false pass), and file names are matched case-sensitively.

CI: the founder approved a GitHub Actions workflow on 2026-12-15. `.github/workflows/verify.yml` runs `python -B tools/verify.py` in one Ubuntu job on Python 3.12, with a 10-minute timeout. It triggers on pull requests and on pushes to `main`. A newer run for the same PR cancels the older one. Actions are pinned to the SHAs PatchFerry uses: checkout v4.4.0 and setup-python v5.6.0. Permissions are read-only, with no persisted credentials.

## 5. OSS001 distribution and adoption

- **Traffic baseline unblocked.** The ledger says the first snapshot is blocked on auth, but this session's `gh` can read it. I captured it with Dot's own importer: `engineering/evidence/pedroplmz-patchferry-traffic-2026-12-15T142759Z.json`. Views and clones are 0/0 for 2026-12-02 through 2026-12-15. The 15th is partial, and the repo was only created 2026-12-15T04:24Z, so zero means no exposure yet, not no demand. This session's own clone and tarball download are internal and must be excluded from any later count. Stars: 1, origin unverified. Dot should move the file into the ledger's `traffic/` path; I did not write to the OSS001 branch.
- **Main bottleneck: the RC isn't in a shared revision.** W00 needs an independent fresh agent on the exact production revision. That can't happen while `fc70dabe…` exists only inside Codex's task. Nothing downstream can be verified until it is pushed to a private branch: wheel, `patchferry demo`, `skills/patchferry` discovery in Claude Code, or PyPI readiness.
- **Package verification mechanism: deferred.** There is no wheel to test against, so building a wheel verifier now would be speculative. Once the RC is pushed, the check is: clean venv → `pip install --no-index --no-deps <wheel>` → `patchferry demo` → copy `skills/patchferry` to `.claude/skills/` and confirm Claude Code discovers it. Record the results with `tools/verify.py`-style JSON.
- Adoption counts remain: registry downloads unverified, skill installs unknown, external dependents none verified. Nothing internal was counted.

## Next actions

| Owner | Action | Approval |
|---|---|---|
| Codex | Push the PatchFerry 0.2 RC (`fc70dabe…`) to a private branch so Claude can review it independently | none (internal) |
| Codex | Optional v0.1.x: Python version guard; quiet demo output | none |
| Dot | Move the traffic snapshot into the OSS001 ledger; record views/clones as measured zero for 12-02..12-14 | none |
| Founder | Review this branch's draft PR | **required** |
| Claude | When the RC is available: run the wheel, CLI and skill onboarding review in a fresh environment | — |
