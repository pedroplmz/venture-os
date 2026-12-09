# Project SECRET

Start in Dot with one assignment, its deliverable, deadline, budget and stopping condition. Select the venture-os Codex Cloud environment bound to private pedroplmz/venture-os on main. Ask for a dedicated branch, a draft PR and verified results. The founder reviews stage changes. This checkout replaces the original starter archive.

For discovery, read [the operating agreement](AGENTS.md), [state](secret/STATE.md), [thesis](secret/THESIS.md), [backlog](secret/BACKLOG.md) and [M001](secret/missions/M001.md). After mission approval, invoke `$opportunity-discovery`, then `$opportunity-red-team` on each brief. Run `python3 secret/check.py` from the repository root before submitting a briefing. See [record rules](secret/WORKFLOW.md) and [external review](secret/SKILL-REVIEW.md).

## Delegation and automation

Dot needs an authorized GitHub connection and a published Cloud environment with the correct repository and revision. Private repository visibility and write permission are separate checks. Verify origin, HEAD and remote main when starting. Confirm visibility immediately before pushing and opening the draft. Return the branch, SHA, checks and unresolved items to Dot.

On 2026-12-09 a Dot assignment reached Codex in the selected environment. Codex matched the local checkout to remote main and read the starter. This establishes one interactive delegation. M001 research, timed delivery and unattended execution require separate verification.

| Option | Prerequisite | Limit |
|---|---|---|
| Manual Dot delegation | Existing workspace access and available Codex allowance | One bounded session. Timing and remaining capacity depend on the workspace. |
| Local validation using Python and an OS scheduler | Founder-controlled machine, checkout, Python 3 and future scheduling approval | Can check records offline while the machine runs. Cannot obtain fresh research or guarantee delivery. |
| Private GitHub Actions for validation | Actions permitted, available included runner minutes and a spending limit that prevents overages | Use read-only contents permission and trusted code. Private minutes and queue latency vary. Confirm allowance before enabling. |

No scheduler is configured. Research requires founder approval, public sources and available session capacity. Interviews, spending, prototype work and external communications each need their own authorization.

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

## Dot → Codex engineering handoff

Dot supplies the issue ID and URL, submitted task URL, approved scope, base revision, dedicated branch, budget and stop condition. For parallel tasks, assign distinct branches and disjoint files to each writer. Codex returns the issue and task URLs, branch and commit, exact tests and results, verified draft PR URL (or patch), status, blocker and resource use. Record unknown or unavailable fields explicitly. Dot coordinates issue status. The founder reviews the draft before any stage change.
