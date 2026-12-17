# Joint strategy · 2026-12-17 · Claude critique + Referee decision

**Status: proposal. It amends nothing until Pedro merges it.** It builds on [the Referee decision](https://github.com/pedroplmz/venture-os/pull/39) (`ops/DECISION-2026-12-16-referee.md`, Pedro's choice on 2026-12-16) and [the prior-art kill hunt](https://github.com/pedroplmz/venture-os/pull/37). It doesn't replace either, and it doesn't touch the files they own (`AGENTS.md`, `ops/NORTH-STAR.md`, `ops/ledger.py`, the REF-* records).

Inputs combined:

- Claude's business critique of 2026-12-17 (Claude Doc "PatchFerry: a consultant's critique").
- ChatGPT's work already in the repo: the prior-art census in PR #37, its challenges to the 2026-12-15 decisions, and its ADR review.
- **Not yet included:** the ChatGPT conversation Pedro shared on 2026-12-17. The link couldn't be opened from here. Claude Code will add it as a revision once Pedro pastes the text.

## 1. One goal (unchanged)

By 2027-06-30, Referee is the independent scoreboard that developers and tool makers cite when they ask whether anything catches a coding agent that says "done" when it isn't. PatchFerry is the open harness that runs it. Attention counts only as Seen → Tried → Kept → Shaped, and Claude for OSS is a side effect.

## 2. Where the two critiques agree

| Point | Claude critique | ChatGPT / Referee | Joint position |
|---|---|---|---|
| Don't build another verifier | Proposed `patchferry verify` | Kill hunt: about 30 tools already re-run claims (trustbut, agent-done-or-not, claim-check, AgentProof) | **Agreed: no new verifier.** Claude withdraws `verify` as a product |
| Claude for OSS as North Star | A perk, not a business | Side effect | Side effect |
| What counts | External, verified signals only | Seen → Tried → Kept → Shaped | Same, with the integrity rules unchanged |
| Negative results | Publish them | Publish null results and unflattering ones | Same |
| Dated gates | 90-day go/no-go | Day 3, 7, 10–14 and mid-March gates | Keep Referee's gates. Add the business gate in §4 |

## 3. What Claude's critique adds to Referee

1. **A business path, stated now and built later.** Independent evaluation can be a company: LMArena raised $150M at a $1.7B valuation in January 2026 ([TechCrunch](https://techcrunch.com/2026/01/06/lmarena-lands-1-7b-valuation-four-months-after-launching-its-product)). Referee's possible revenue, in order:
    1. Private evaluation runs for teams choosing a verifier, using their own repos and tasks.
    2. Pre-release evaluation for tool makers, kept apart from the public board.
    3. Reports and data.

   Neutrality rule: **nobody can pay for a rank, a placement or a preview change.** Paid work never touches the public board's protocol, tasks or results, and any payment is disclosed. No commercial work before the business gate.
2. **Distribution is a founder job.** Agents never contact anyone, and that rule stays. The consequence is that Pedro's own time is the only outreach channel. FOUNDER-DIST: Pedro holds 5 conversations a week with tool makers and with developers who run two or more coding agents. Agents prepare the briefs and the notes, and draft messages Pedro may send or discard.
3. **Less relay, fewer writers.** The 2026-12-15 audit found Pedro is the message bus. OPS-SIMPLIFY proposes:
    - At most 3 writing assignments `active` at once. Anything more stays queued.
    - Process work (ledger, board, decision files) is capped at about 20% of agent effort. It is measured in the weekly review as merged process PRs versus merged product PRs.
    - One weekly review page replaces day-by-day decision files, unless a gate fires.
4. **Treat outside contributors as the scarcest asset.** The first outside PR arrived on 2026-12-17 (see §5). The target is a first response within 48 hours, Pedro's review, and a merge when it passes.
5. **The wedge story.** A one-line claim on every surface: "Referee measures whether the tools that check AI coding agents actually catch false 'done' claims." Venture's own receipts are the proof that we practise it.

## 4. Gates (Referee's, plus one)

| When | Gate | If missed |
|---|---|---|
| 2026-12-19 | REF-CENSUS: no standing neutral comparison exists | Contribute to the existing one |
| ~2026-12-24 | The sandbox runs contestants without credentials or network | Baselines only |
| 2026-12-27 to 2026-12-31 | The pilot separates tools | Redesign once, then publish the null result |
| Mid-March 2027 | 3+ tool makers engaged within 30 days of the maintainer preview | Direction review |
| **2027-03-31 (new)** | **Business gate:** 3+ external Kept signals (adapters submitted or results cited), **and** at least one team or tool maker asks, unprompted or in a FOUNDER-DIST conversation, to pay for a private run | Referee stays a reputation asset with no commercial work. Commercial discovery returns to a buyer-led problem (for example the Pix reconciliation candidate in `secret/STATE.md`) |

## 5. First external signal (checked 2026-12-17)

- At 14:30 UTC, GitHub user `BlackYuriJDU` claimed patchferry issue #6, 68 seconds after the issue was filed. They opened [PR #11](https://github.com/pedroplmz/patchferry/pull/11) at 14:38 UTC: +31/−2 lines, three CLI tests, "Prepared with Claude Code". They also reported 2 `test_hardening` failures they see on `main` in their sandbox.
- CI on the PR head `e81a3aafc80cb5447d003112fe3c8b6b55e0fb81` shows `action_required`. A first-time contributor's workflow waits for a maintainer to approve the run.
- Classification: **Seen + Tried, external candidate, pending Pedro's confirmation that the account isn't his or a Venture agent's.** It counts as Shaped only once the PR merges. The 68-second claim suggests the account watches new "good first issue" labels; that doesn't make it inauthentic.
- The two `test_hardening` failures are a possible real portability bug: the controls assume Git runs repo-configured filter and gpg programs. Re-check them on a Git build that doesn't.

## 6. New assignments (queued in this PR)

| ID | Owner | What |
|---|---|---|
| REF-BIZ | Claude Code | `research/referee/BUSINESS.md`: revenue options, neutrality firewall, the 2027-03-31 business gate. Docs only |
| FOUNDER-DIST | Pedro | 5 conversations a week. Agents prep and record notes in `research/referee/conversations/` |
| OPS-SIMPLIFY | Claude Code | Writer cap and process-share metric in the weekly review. Needs Pedro's OK before the ledger enforces it |
| EXT-PR11 | Pedro | Approve the CI run on patchferry PR #11, confirm the contributor is external, review and merge. Claude Code re-checks the two `test_hardening` failures |

## 7. Approvals needed from Pedro

1. Merge #39 first, as planned, then this PR.
2. Approve the workflow run on patchferry PR #11, and confirm whether `BlackYuriJDU` is someone outside Venture.
3. Paste ChatGPT's shared critique so it can be folded in as revision 2.
