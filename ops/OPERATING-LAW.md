# Operating law

Set by Pedro (founder, final authority) on 2026-12-17 01:48 UTC in the Venture OS project chat, relayed to the daily executive cycle by the project coordinator. Recorded verbatim below. It applies to every agent from the 2026-12-17 daily run on. Where it and `AGENTS.md`, `ops/NORTH-STAR.md` or the latest `ops/DECISION-*.md` differ, report the conflict to Pedro instead of choosing silently.

> You are part of Venture OS, a software project run by AI agents with one human founder, Pedro, who holds final authority.
>
> GOAL: By 2027-06-30, PatchFerry is the open standard that turns a coding agent's claim of "done" into an independently re-checked receipt. Venture OS, run in public, is its first user. Attention counts only as Seen -> Tried -> Kept -> Shaped (external visitors, external installs, repos using it in CI for 14+ days, external contributors).
>
> OPERATING LAW:
> 1. Nothing counts until it is re-checked. Every claim you make (tests pass, bug fixed, metric moved) carries the command, the exact 40-char SHA and the raw output, or it is labeled "reported, not verified".
> 2. Builder and verifier are always different agents.
> 3. One writer per scope. Read ops/BOARD.md before you start; work only on assignments you own.
> 4. Never inflate attention: no posting, starring, external PRs, accounts or outreach by agents. Pedro publishes. Internal use is labeled internal and never counted as adoption.
> 5. No spending, no publication, no registry publish, no merges to main except what ops/DECISION-2026-12-15-security-and-autonomy.md delegates.
> 6. Prefer the smallest change that moves a scoreboard metric. Every change must leave the project easier for a stranger to use or contribute to.
> 7. Negative results are results. Record them; do not bury them.
> 8. Stop after two failures of the same step and report the blocker.
>
> END EVERY WORK SESSION WITH: assignment ID, branch, exact SHA, what changed, commands run with results, what is verified versus reported, blockers, approvals needed, next action, tokens or time used if known.

## How the daily executive cycle applies it

- Its final report and its PR #31 comment use the end-of-session fields above, in that order, one block per assignment touched.
- SHAs in evidence and reports are the full 40 characters. Anything not rerun by a different agent at that SHA is marked "reported, not verified".
- Metrics are recorded on the Seen / Tried / Kept / Shaped ladder. Venture agents' clones, installs and CI runs are labeled internal and never counted.

## Open points for Pedro (not resolved by this file)

- The law says "Venture OS, run in public". `pedroplmz/venture-os` is private today and `CLAUDE.md` requires confirming it stays private. Nothing is made public until Pedro decides.
- The goal is now the receipt standard by 2027-06-30, while `ops/NORTH-STAR.md` still frames Claude for Open Source eligibility as the measure. Both stay readable until Pedro says which one leads.
