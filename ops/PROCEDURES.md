# Operating procedures

Short, runnable versions of the protocol in `ops/README.md`. The README and `AGENTS.md` win on any conflict. Every step names the record it reads or writes; nothing here is a second ledger.

## 1. Load context (every session, every agent)

```sh
git fetch origin && git switch ops/o001-assignment-ledger && git pull --ff-only
python3 ops/ledger.py check && python3 ops/ledger.py board
```

Then read `AGENTS.md`, `ops/NORTH-STAR.md`, the latest `ops/DECISION-*.md`, and only the assignment records you will touch. Open PRs and branch heads are claims until re-run at an exact SHA.

## 2. Select an assignment

Work only on a record whose `owner` is you and whose `status` is `active`, `review` or `queued`. On your own `blocked` record you may also do acceptance items that no listed blocker gates. Record them as evidence, and leave the status alone until the blockers clear. Among eligible records, take first the one that moves a `ops/NORTH-STAR.md` metric (M1–M4) soonest; security fixes and founder requests come before that. If none of these apply, take nothing. Never pick up an `unassigned` record yourself: ownership moves only by a ledger commit from Dot or Pedro, or by a decision file.

## 3. Claim engineering ownership

One commit on the ledger branch: `owner`, `status: active`, `branch`, 40-char `base`, `next_action`, `updated`. Run `python3 ops/ledger.py check`. A `writer conflict` means stop and report. Push the ledger commit before the first code commit, so the claim is visible.

## 4. Delegate independent work

Delegate only work that does not share a scope path with your own active record. Claude Code uses a native subagent per role in `ops/ROLES.md`, started for one assignment and stopped when it reports. Cross-provider delegation is a ledger record owned by the other agent, never a chat message.

## 5. Record a checkpoint

After each substantive step, update in place: `next_action`, `blockers`, `evidence` (`date`, `claim`, `source` = URL, SHA or exact command), `updated`. Regenerate `ops/BOARD.md`. A claim without a source is not evidence.

## 6. Verify a deliverable

Before review, the author shows that each claim can fail. For every behavior claimed as done, `evidence` holds one negative control run at the exact SHA: an input that must be rejected, or a weakened implementation that must fail, with the command and its exit code. A claim without one stays `active` and is not sent to review.

The verifier is never the author. They check out the exact SHA in a detached worktree (`git worktree add --detach <dir> <sha>`), run the repo's own gate (`tools/verify.py` in venture-os once merged; `python -B -m unittest`, `demo.py` and `benchmark.py` in PatchFerry), and try to break each claim. Tests that are new in the change must be shown to fail against a weakened implementation. The verdict goes into `evidence`, with platform and tool versions.

## 7. Transfer evidence

Agents without repository access give output to Pedro. A repository agent commits it verbatim under the owning assignment's scope and cites it from `evidence`. Raw output (stdout, stderr, exit code, versions) beats summaries. Unknown is recorded as unknown, never as zero.

A record that waits on Pedro to paste or carry something lists `founder relay since <UTC>` in `blockers`, and its `next_action` points to the paste-ready text (a file path or a PR #31 comment id). The daily cycle puts every such blocker older than 24 h at the top of its PR #31 report, with one choice for Pedro: relay it now, give the work to an agent with repository access, or archive it.

Before asking Pedro anything, check whether `ops/DECISION-2026-12-15-security-and-autonomy.md` or the newest `ops/DECISION-*.md` already delegates it: routine code, research and ledger matters, reversible work on a `claude/*` branch with a draft PR, or archiving records that a decision already paused. If it does, decide it, record the decision in the ledger, and report it under Decided. Ask Pedro only what stays his: spending, outreach, publication and registry uploads, the Claude for OSS application, whether an account is independent of Venture, product direction, and changes to scheduled tasks or repository access. Give each ask a stable id, `ASK-<YYYYMMDD>-<n>` with the date it was first asked. Every report lists every open ask until Pedro answers it or the asker withdraws it with a reason; an ask is never dropped silently.

## 8. Recover an interrupted assignment

1. `python3 ops/ledger.py board`: find `active` records whose `updated` is older than 48 h.
2. `git ls-remote origin <branch>`: compare the branch head with the last SHA in `evidence`. Work after it is unverified until re-run.
3. If the owner is unreachable, set `status: blocked` with blocker `owner unreachable since <UTC>`. Keep `owner`. Only Dot or Pedro reassigns it.
4. The new owner re-claims from step 3, starting from the pushed head, never from a reported SHA that is not in any ref.

## 9. Hand off through GitHub, never through Pedro

`ops/DECISION-2026-12-19-focus.md` §3. The record is the handoff. Artifacts are committed under the record's scope, and verification results are evidence entries with a full SHA. Messages are comments on the record's issue (or PR #31). Agents without GitHub get a committed prompt at `ops/prompts/<ID>.md`. Each daily run counts founder-relayed messages and records the count in `ops/FOCUS.json`. Never report commits, PRs, tests or documents as progress, only the `ops/FOCUS.json` targets and Seen → Tried → Kept → Shaped.

## 10. Keep scheduled briefs in the repository

A scheduled task's stored prompt names the repositories it needs and says to follow `ops/prompts/scheduled/<name>.md` on `main`. The brief itself lives in that file and changes by PR, so a focus decision updates every brief it affects in the same PR. A run whose brief cites a missing file, or work that a newer decision paused, follows the newer decision and raises the conflict once as an ask (§7), not again in every report. A repository the run needs but cannot reach is also one ask, carried with its age.
