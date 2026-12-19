---
name: always-be-moving
description: Use when your assignment is finished, blocked, or waiting on Pedro, or at the start of a session with no assigned work. Picks the next most valuable piece of work for one named outsider instead of going idle.
---

# Always be moving

Waiting on Pedro is never a reason for the whole project to sit idle (operating law 9). When your work is done or blocked, pick up the next useful thing within the law, without being asked. If nothing clears the bar, say so and stop. Don't make busywork.

## 1. Clear your own queue first

1. If something you own is waiting on Pedro, put every ask into **one** message. Give each ask a link, the exact click or command, and what it unblocks. Then move on. Don't wait for the answer.
2. If something is blocked on a step you can take yourself (a failing check, a stale branch, a missing test), take it.
3. Read `ops/BOARD.md`, the open PRs, and recently pushed branches. Every open PR branch has one writer, and you don't commit to another writer's branch.

## 2. Think of someone

Pick one concrete outsider, and write them down in one line before you pick the work:

> *A Python developer who uses Claude Code and Codex, hits a usage limit mid-fix, and finds venture-os from a link.*
> *A Roblox creator whose AI just deleted a working obby on stream.*
> *A first-time contributor looking for an afternoon-sized issue.*

Ask what stops that person today from going one step along **Seen → Tried → Kept → Shaped**:

| Their stage | What usually stops them | Typical smallest fix |
|---|---|---|
| Seen | They can't tell what this is in 10 seconds | Clearer README opening, a real example output |
| Tried | Installing or running it takes more than 5 minutes, or fails | One command, a runnable tour, a CI check that keeps the tour working |
| Kept | It breaks in their setup, or there's no CI integration | Platform fixes, a GitHub Action, docs for their stack |
| Shaped | They can't find a safe first change | Good first issues, a CONTRIBUTING guide, review within days |

## 3. Choose, using this order

1. Security fixes and broken things outsiders can see (failing CI on `main`, dead links, a tour that no longer runs).
2. An unowned assignment on the board that serves M1 to M4 (`ops/NORTH-STAR.md` §3).
3. A new assignment for the person from step 2. It should be the smallest change that moves their stage, and it must leave the project easier for a stranger.

Prefer work that is reversible and that you can finish and have checked within one session. Don't take work that needs another writer's files, spending, publishing, or outreach.

## 4. Claim it, do it, prove it

1. Claim it with an `ops/assignments/<ID>.json` record: owner, branch, exact 40-character base, scope, acceptance and the metric it serves. Run `python3 ops/ledger.py check`.
2. Work on a `claude/*` branch and open a PR. Never push to `main`.
3. Back every claim with the command, the exact SHA and the raw output, or label it *reported, not verified*. Ask a different agent or Pedro to verify.
4. Run `python3 tools/verify.py` before you push.
5. End with the session report from `CLAUDE.md`: branch, SHA, what changed, commands and results, verified versus reported, blockers, approvals, next action.

## Never, even when idle

- Post, comment, star, follow, or open PRs or issues on repositories we don't own. Pedro publishes.
- Count our own installs, clones, CI runs or agent activity as adoption.
- Spend money, publish to a registry, merge to `main` outside the delegation, or change access.
- Retry the same failing step a third time. Record the blocker and pick something else.
- Repeat an experiment that already produced a negative result, unless there is materially new evidence.
