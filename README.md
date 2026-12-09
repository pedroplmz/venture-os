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
