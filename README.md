# Venture OS — Project SECRET

AI-native venture studio, run in the open (being prepared for public visibility since 2026-12-17). Founder retains final decision authority. Current mission: discover commercially valuable overlooked work problems, not build a product prematurely.

Read AGENTS.md, secret/THESIS.md, secret/STATE.md, secret/BACKLOG.md and secret/missions/M001.md. Use dedicated branches and reviewable PRs for ongoing changes. No additional spending, external contact, publication, production deployment, employer material, sensitive data access or irreversible actions without approval.

## Offline evidence CLI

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

## Quality gate

`python3 tools/verify.py` runs every tracked `test_*.py` directory with `python -m unittest discover -s <dir>` plus tracked `*.test.cjs`/`*.test.mjs` files with `node` and `secret/check.py`, then prints one JSON report with the exact revision, dirty flag, Python/Git versions and per-suite counts. It exits 1 if any suite fails, any suite runs zero tests, or no suite is found. Use `--repo <path>` to check another checkout or worktree. Attach the report to a handoff as the "exact tests and results". Its own tests: `python3 -B -m unittest discover -s tools/tests`.

## Dot → Codex engineering handoff

Dot supplies the issue ID and URL, submitted task URL, approved scope, base revision, dedicated branch, budget and stop condition. For parallel tasks, assign distinct branches and disjoint files to each writer. Codex returns the issue and task URLs, branch and commit, exact tests and results, verified draft PR URL (or patch), status, blocker and resource use. Record unknown or unavailable fields explicitly. Dot coordinates issue status. The founder reviews the draft before any stage change.

The local discovery and red-team skills use [the discovery workflow](secret/WORKFLOW.md). The [skill review](secret/SKILL-REVIEW.md) records the pinned external references.
