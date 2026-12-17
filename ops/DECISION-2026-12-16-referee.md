# Decision · 2026-12-16 · Become the referee

**Decided by Pedro in chat on 2026-12-16 at about 23:13 São Paulo time. Drafted by Claude (MD/CTO). It takes effect when Pedro merges this PR.** Until then the daily executive run treats it as the pending direction and builds nothing that depends on it.

## Decision

Venture builds no coding-agent claim verifier. It runs **Referee** (working name; "ClaimBench" is taken), an independent, reproducible and continuously updated comparison of the tools that claim to catch a coding agent's false "done". PatchFerry becomes the open harness that runs it.

Goal: by 2027-06-30, Referee is the independent scoreboard that developers and tool makers cite when they ask whether anything actually catches a coding agent that says "done" when it isn't. Commercial work waits until the project is used and known.

## Why

1. **Building a verifier is a closed gap.** The prior-art kill hunt ([PR #37](https://github.com/pedroplmz/venture-os/pull/37), `research/prior-art/RECEIPTS.md`) lists about 30 tools that already rerun claims and post receipts. Claude spot-checked trustbut's public README on 2026-12-16: it reruns tests in a worktree at head, runs new tests against base, and posts a sticky PR receipt. agent-done-or-not could not be fetched (rate limit), so that row stays as reported.
2. **Measuring how often agents lie is also crowded:** overclaim, the nuhuh False Done Rate benchmark, sriram369/claimbench and several 2026 papers.
3. **What is missing is a neutral, standing, tool-against-tool comparison** with honest controls, raw outputs and a maintainer right of reply. overclaim is the closest: it tests two cheap detectors on 98 claims. ChatGPT's census confirms or kills this narrower gap by day 3 (REF-CENSUS).

## What changes

| Area | Before | After |
| --- | --- | --- |
| North Star | Qualify for Claude for OSS | Referee becomes the cited independent scoreboard; Claude for OSS is a side effect (track D, 20 external contributors, fits a benchmark with outside adapters) |
| Scoreboard | M1–M4 | Seen (external visitors) → Tried (external harness runs or installs) → Kept (tool makers who submit adapters or cite results) → Shaped (external contributors). M1–M4 stay as the internal decision filter |
| PatchFerry | Handoff CLI, then "receipts" | Harness: sandboxed run at an exact SHA, adapter interface, fenced parallel runner using the existing SQLite leases |
| PF-EVAL, PF-VERIFY | Queued | Archive: superseded by Referee and by the closed receipts gap |

Neutrality rules: preregistered protocol, pinned tool versions, default and maintainer configs, every raw output published, 7-day maintainer preview with right of reply, conflict of interest disclosed, and unflattering and null results published.

Safety rules: third-party contestants run only in isolated containers without credentials or network, after a security review of the pinned version. No paid APIs without Pedro's approval. Agents never contact maintainers; Pedro sends any message.

## New assignments (queued in this PR)

| ID | Owner | First output |
| --- | --- | --- |
| REF-ADR | Claude Code | `docs/adr/0001-referee-harness.md` in patchferry, then tickets REF-H1 to REF-H8 for Codex |
| REF-PROTOCOL | Muse | `research/referee/PROTOCOL.md` and a 24-task pilot with sealed labels |
| REF-CENSUS | ChatGPT | `research/referee/CENSUS.md`: contestants, referee prior-art verdict, name check |
| REF-POLICY | Claude | Neutrality policy, maintainer note draft, positioning |
| PRIOR-ART | ChatGPT | PR #37, in review |

Full plan, roles and paste-ready prompts: the Claude doc "Venture OS — autonomous operating plan and agent prompts" (Pedro has the link).

## Gates and reversal

- **Day 3 (2026-12-19):** if REF-CENSUS finds a standing neutral comparison of claim verifiers, contribute to it instead of competing.
- **Day 7:** if the sandbox can't run contestants without exposing credentials or network, run baselines only.
- **Day 10–14:** if the pilot can't separate tools, redesign once. If a second pilot also fails, stop and publish the null result.
- **Mid-March 2027:** fewer than 3 tool makers engaged within 30 days of the maintainer preview triggers a direction review.
