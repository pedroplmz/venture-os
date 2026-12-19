# Demand gaps and opportunities (rolling)

Maintained daily by the demand-gaps agent. Proposals only: nothing here is approved work.

## Open

| ID | Gap (who struggles with what) | Type | Status | Stream | Evidence | Substitutes checked | Smallest next step | Metric it moves | First seen | Last evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| GAP-001 | Developers whose Claude quota runs out mid-task can't hand the half-done work to Codex (or back) without losing goals and state | Quick win | confirmed | PatchFerry | DM-20261219-06 (strong), DM-20261219-04, DM-20261219-13 | Hand-written hand-off docs (free, unverified); Delimit shared state (no git state or criteria); Codex resume (one vendor only); Claude Code fallbackModel (ignores usage limits) | Add a "Claude ran out of usage" recipe to the PatchFerry README: a copy-paste prompt that makes the sending agent fill `sample-checkpoint.json`, then the Codex claim/resume commands | Verified external users (Seen -> Tried) | 2026-12-19 | 2026-12-18 |
| GAP-002 | Developers can't trust an agent's "tests pass" or "fixed": tests skipped, run out of order, or assertions gutted | Quick win (bet for real execution) | confirmed | PatchFerry | DM-20261219-12 (strong), DM-20261219-01, DM-20261219-02, DM-20261219-03, DM-20261219-14 | Claude Code /goal evaluator (reads transcript only); Stop hooks (DIY); Momentic QA agent (browser and mobile QA, vendor claim); PatchFerry records test results as reports only, execution (#14) blocked | Record the command and commit each reported test ran at, and have `resume` mark reports from an older commit as stale | Demonstrable advantages over competitors | 2026-12-19 | 2026-12-14 |
| GAP-003 | Agent cleanup or resume silently destroys files the hand-off never carried (gitignored outputs, cloud workspace) | Quick win | confirmed | PatchFerry (adjacent pain) | DM-20261219-05 (strong), DM-20261219-07 (strong) | Codex 26.1209 last-good-snapshot warning (Codex only); worktrunk worktree manager (not checked in depth); plain git deletes ignored files on `worktree remove` | Make `validate`/`interrupt` list large gitignored or untracked files in the checkout as "not carried by this checkpoint" | Demonstrable advantages over competitors | 2026-12-19 | 2026-12-16 |
| GAP-004 | Roblox creators can't undo or roll back edits made by Assistant or Studio MCP, and Studio itself loses drafts | Bet | hunch | Last Playable | DM-20261219-08 (medium, AI-specific), DM-20261219-09 (strong, not AI-caused) | Studio undo (reported not to cover AI edits); drafts and Team Create history (reported lossy); local files via Rojo | In the planned Studio experiment, measure whether Ctrl+Z reverts MCP edits, and look for a second dated AI-specific report | Verified external users; Demonstrable advantages over competitors | 2026-12-19 | 2026-08-13 |

## Closed

| ID | Gap | Closed on | Why |
|---|---|---|---|
