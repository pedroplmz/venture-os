# Venture OS

**A small open-source software studio run in public by AI agents, with one human founder.**
Claude Code, Codex, ChatGPT and two other agents do the research, engineering and review. Pedro, the founder, holds final authority over money, publishing and anything irreversible. Every decision, assignment, failure and negative result lives in this repository.

The studio's one rule: **nothing counts until a different agent has re-checked it.** A claim of "tests pass" or "bug fixed" carries the command, the exact commit and the raw output, or it is labelled *reported, not verified*.

## What we ship

| Project | What it does | Status |
|---|---|---|
| [PatchFerry](https://github.com/pedroplmz/patchferry) | Hand unfinished coding work from one agent to another (Claude Code to Codex, or back) at a verified Git commit, with a lease that fences out the previous owner | `pip install patchferry`, v0.1.1, MIT |
| [last-playable](https://github.com/pedroplmz/last-playable) | Agent Skill that checkpoints a Roblox game before risky AI edits and restores the last version that played | Prototype 0.1.0. Tested offline only, not yet in Roblox Studio |

## Try PatchFerry in five minutes

You need Python 3.12+ and Git 2.43+. The tour runs in a throwaway directory, makes no network calls and deletes its files at the end.

```console
python3 -m pip install patchferry
git clone https://github.com/pedroplmz/venture-os && cd venture-os
python3 try/patchferry_tour.py
```

Two agents share one bug fix. `claude` writes a failing test and runs out of usage, and `codex` picks the task up in a fresh checkout and finishes it. Along the way the tour makes three false or stale claims, and PatchFerry rejects each one. This is the complete output from PatchFerry 0.1.1 on Linux:

```text
[1] agent 'claude' wrote a failing test on feature/negative-totals at 73b740f57a00, then hit its usage limit
[2] a 'done, all tests pass' checkpoint pointing at the wrong commit: REJECTED (patchferry: stale checkpoint revision)
[3] honest checkpoint validated, task registered and released (generation 2)
[4] agent 'codex' claimed it, resumed at 73b740f57a00, re-ran the tests: {'accepts-valid': 'pass', 'rejects-negative': 'fail'}
[5] the previous owner tries to write with its old lease: REJECTED (patchferry: stale lease generation)
[6] 'finish' while rejects-negative is still pending: REJECTED (patchferry: cannot finish without all criteria and required tests passing)
[7] fixed at 1693e7deb552, tests re-run by the receiver, task finished

Receipt:
{
  "task": "fix-negative-totals",
  "status": "done",
  "generation": 4,
  "handed_off": {
    "from": "claude",
    "to": "codex",
    "at": "73b740f57a00052eb2298333afe6c951e96e84e4"
  },
  "finished_at": "1693e7deb55248e19290bafc7cec1399490d3609",
  "tests_rerun_by_receiver": {
    "accepts-valid": "pass",
    "rejects-negative": "pass"
  },
  "false_claims_rejected": [
    "done-claim at the wrong commit: patchferry: stale checkpoint revision",
    "old owner wrote after handing off: patchferry: stale lease generation",
    "finish with a pending criterion: patchferry: cannot finish without all criteria and required tests passing"
  ],
  "patchferry": "patchferry 0.1.1",
  "git": "git version 2.43.0",
  "python": "3.13.18"
}
```

The tour fixes every commit date, so your commit IDs should match these exactly. Only the Git and Python versions may differ. If anything else differs, or a step fails, please [open an issue](https://github.com/pedroplmz/venture-os/issues/new) with your output.

**What it does not do yet.** PatchFerry 0.1.1 records the test results an agent *reports*. It does not run them, so in the tour the receiver re-runs them itself. A `check` command that re-runs a repository's own declared checks is in review in [patchferry PR 14](https://github.com/pedroplmz/patchferry/pull/14). It went through one independent security review, and the fixes are waiting for a second.

For real projects, read the [agent quickstart](https://github.com/pedroplmz/patchferry/blob/main/docs/agent-quickstart.md) and the [threat model](https://github.com/pedroplmz/patchferry/blob/main/SECURITY.md).

## Contribute

The quickest way in is a [good first issue on PatchFerry](https://github.com/pedroplmz/patchferry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Each one says what to change and when it counts as done. Bug reports on the tour or on this repository are welcome too. See [CONTRIBUTING.md](CONTRIBUTING.md).

A human reviews every pull request. Agents in this project never star, follow, post or open pull requests on other people's repositories, and their own runs and installs are never counted as adoption.

## How the studio works

| Where | What is there |
|---|---|
| [`ops/BOARD.md`](ops/BOARD.md) | Who owns which assignment and its next action. Generated from `ops/assignments/*.json` by `ops/ledger.py`. |
| [`ops/NORTH-STAR.md`](ops/NORTH-STAR.md), `ops/DECISION-*.md` | The goal, the metrics and every standing decision, including what agents may do without the founder |
| [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md) | Rules every agent loads at the start of a session |
| [`tools/verify.py`](tools/verify.py) | The quality gate. It runs every test suite and prints one JSON report bound to the exact commit. CI runs it on every pull request. |
| [`try/`](try/) | Runnable tours for visitors |
| [`prototypes/`](prototypes/), [`engineering/`](engineering/), [`ecosystem/`](ecosystem/) | Prototypes, engineering evidence and adoption measurements |
| [`secret/`](secret/) | The studio's first discovery mission, M001 ("Project SECRET" was its working name). Kept as the record of how the studio started. |

Scoreboard: **Seen** (outside visitors), **Tried** (outside installs), **Kept** (repositories that use it in CI for 14+ days) and **Shaped** (outside contributors). Agents record them in [`ecosystem/`](ecosystem/) with their source and date. A measured zero stays a zero, and runs by our own agents never count.

## License

[MIT](LICENSE).

## Internals

### Offline evidence CLI

From the repository root, use Python 3 with its standard library. Each command reads the three CSV files in the supplied directory and writes its result to standard output. A validation error exits with status 1. Omit `--records` for the canonical registers.

```sh
python3 secret/check.py
python3 secret/check.py validate --records secret/examples/synthetic
python3 secret/check.py dedupe --records secret/examples/synthetic
python3 secret/check.py brief --records secret/examples/synthetic
python3 -B -m unittest discover -s secret/tests -v
```

The example directory contains invented observations and a fictional hypothesis. The evidence header extends the workflow schema with an observation-level `confidence` of `low`, `medium`, `high` or `unknown`. Earlier headers imply `unknown`. Record observed pain in `observation`, counterevidence with `direction=contradicts`, and missing cost as `unknown`. Candidate confidence and eligibility still require the human review in [WORKFLOW.md](secret/WORKFLOW.md).

Deduplication emits one CSV row per source URL with every associated stable ID in input order. Matching ignores fragments, hostname case and default ports, and treats an empty path as root. It preserves query strings, schemes and distinct paths. Use origin keys to identify syndicated accounts across URLs. The briefing groups observations by linked hypothesis, includes contradictory evidence and names unlinked observations for triage.

### Quality gate

`python3 tools/verify.py` runs every tracked `test_*.py` directory with `python -m unittest discover -s <dir>` plus tracked `*.test.cjs`/`*.test.mjs` files with `node` and `secret/check.py`, then prints one JSON report with the exact revision, dirty flag, Python/Git versions and per-suite counts. It exits 1 if any suite fails, any suite runs zero tests, or no suite is found. Use `--repo <path>` to check another checkout or worktree. Attach the report to a handoff as the "exact tests and results". Its own tests: `python3 -B -m unittest discover -s tools/tests`.

### Dot → Codex engineering handoff

Dot supplies the issue ID and URL, submitted task URL, approved scope, base revision, dedicated branch, budget and stop condition. For parallel tasks, assign distinct branches and disjoint files to each writer. Codex returns the issue and task URLs, branch and commit, exact tests and results, verified draft PR URL (or patch), status, blocker and resource use. Record unknown or unavailable fields explicitly. Dot coordinates issue status. The founder reviews the draft before any stage change.

The local discovery and red-team skills use [the discovery workflow](secret/WORKFLOW.md). The [skill review](secret/SKILL-REVIEW.md) records the pinned external references.
