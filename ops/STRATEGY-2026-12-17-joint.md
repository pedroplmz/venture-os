# Joint strategy · 2026-12-17 · revision 2

**Status: proposal. It amends nothing until Pedro merges it.** This revision merges three inputs:

- Claude's business critique (2026-12-17).
- ChatGPT's two critiques from the conversation Pedro shared on 2026-12-17: a B2B "AI engineering economics" version, then an open-source-first version written after Pedro answered.
- Pedro's own position.

It builds on [the Referee decision](https://github.com/pedroplmz/venture-os/pull/39) and [the prior-art kill hunt](https://github.com/pedroplmz/venture-os/pull/37). Nothing already built is thrown away, and it doesn't touch the files those PRs own (`AGENTS.md`, `ops/NORTH-STAR.md`, `ops/ledger.py`, the REF-* records). After #39 merges, its owner carries §2 into `ops/NORTH-STAR.md`.

## 1. Pedro's position (the frame for everything below)

- Reliability first: code, product, foundation and confidence before any big claim.
- Build simple, efficient tools that developers actually use and share, in the way skill packs like Superpowers spread. Help people first; profit comes later.
- An autonomous AI organisation does the building.
- Competitors aren't a reason to stop. Build something better.
- He agrees with ChatGPT's point 8: he personally stays close to the people who use the product.

## 2. One mission, one goal, one product at a time

**Mission** (ChatGPT's draft, kept): Venture is an AI-native lab that builds open-source tools to make AI-assisted work more reliable, efficient and accessible. Products are useful before they are profitable, independently verified before they are promoted, and simple enough for one developer to adopt without asking anyone.

**Goal to 2027-06-30:** PatchFerry is the tool developers reach for to **switch coding agents mid-task without losing work**. Every resume is **independently re-checked**: the receiving agent re-runs the recorded acceptance checks before it continues. This finally makes PatchFerry do what its "re-checked receipt" promise says.

**Product order:**

| Order | Product | Role | Why |
|---|---|---|---|
| Now | **PatchFerry resume** (`/patchferry resume` for Claude Code and Codex) | Primary product | Strongest existing foundation; a problem Venture hits daily (usage limits, Claude ↔ Codex) |
| Inside PatchFerry | **Proof** (re-check on resume, and on demand) | Feature, not a separate product | Claude's critique and ChatGPT's "Proof" are the same idea; it sets PatchFerry apart from note-based handoff tools |
| Next candidate | **Economy** (where an agent session wastes tokens) | Decided at day 76–90 | Ties back to Pedro's original AI-cost thesis and the "cost per successful task" metric |
| Capability | **Referee** (the #39 harness) | Internal evaluation that proves our claims against the best alternatives | Kept, but not sold as "neutral" while we build competing tools. A public standalone leaderboard waits for the 2026-12-19 overlap check (SAICA-Bench, overclaim) |
| Later | Private evaluations and AI-workflow economics for teams | Commercial option | Only after Stage 2 adoption, or if a team asks first |

## 3. Are competitors a problem?

No. A crowded field proves the problem is real. The risk is being **indistinguishable**, not having rivals. We therefore change the research rule:

- **Retire "GAP CLOSED" as an automatic kill.** The strongest competitor becomes the baseline we must beat, on a measure users care about. In handoff those are agent-handoff, showagent, AgentCarry and Entire Checkpoints. In verification they are trustbut and agent-done-or-not.
- **We drop an idea only when** repeated evidence shows we can't measurably beat that baseline, or that developers don't care about the difference.
- **Interoperate where cheap:** read and write in-toto statements, and support Claude Code and Codex hooks. Being compatible makes switching to us costless.

## 4. Reliability first: the product bar

A release candidate ships only when it meets all eight properties (ChatGPT's list, adopted as acceptance criteria):

| Property | Target |
|---|---|
| Understandable | One sentence explains it |
| Installable | Under 60 seconds |
| Demonstrable | Visible benefit in under 2 minutes |
| Accessible | Free core |
| Portable | Claude Code and Codex at least |
| Reliable | Independently tested, reproducible, CI on 3 OSes |
| Shareable | A 30-second demo script exists, with only claims we reproduced |
| Retainable | Useful again without reconfiguring |

The existing release gates stay as they are: independent verifier, reviewed digests, security review.

## 5. How Venture runs

- **Roles stay** (ChatGPT's revised structure). Each agent owns one outcome, measured by output, not by coordination.
- **Two changes from Claude's critique:**
    - At most 3 writing assignments are `active` at once.
    - Internal management is capped at about 5% of effort and reported in the weekly review.
- **Effort split for the next 30 days:**

  | Workstream | Share |
  |---|---|
  | Product engineering | 40% |
  | Reliability and independent testing | 25% |
  | Research | 15% |
  | Developer experience and distribution prep | 15% |
  | Internal management | 5% |

  There is no monetisation workstream yet.
- **The dogfooding loop drives discovery:** agents do real work, log recurring failures, build a small mechanism, a different agent evaluates it, and it is released or archived. Internal use is always labelled internal and never counted as adoption.
- **Pedro's 3 hours a week:**
    - 2 conversations with developers who use two or more coding agents: 60 min
    - a demo and review of the product: 45 min
    - decisions: 30 min
    - reading findings: 30 min
    - buffer: 15 min

  Agents prepare everything. Pedro sends every outside message (law 4 is unchanged).
- ~~**Venture OS stays private.**~~ Superseded on 2026-12-19: Pedro merged PR #38 and made venture-os public (`ops/DECISION-2026-12-19-focus.md` §5).

## 6. Scoreboard

The open-source scoreboard stays Seen → Tried → Kept → Shaped. Stage 2 milestones (aspirational; unknown is kept separate from zero; internal and agent activity is excluded):

| Metric | Milestone |
|---|---|
| External developers who tried it | 25 |
| Confirmed repeat users | 10 |
| External GitHub stars | 100 |
| Independent community mentions | 3 |
| External contributors with merged PRs | 3 |
| Unsolicited feature requests | 5 |
| Results reproduced independently | 5 |

Claude for OSS stays a side effect, checked quarterly. There are no revenue targets in phase 1. If a team asks to pay early, Pedro decides.

## 7. 90-day plan and gates

| Days | Dates | Objective | Gate |
|---|---|---|---|
| 1–7 | to 2026-12-24 | Finish reliability work. Run REF-CENSUS (2026-12-19) on SAICA-Bench and overclaim. Compare resume against agent-handoff and AgentCarry | Overlap found → no standalone public leaderboard; Referee stays internal |
| 8–21 | to 2027-01-07 | Build the `/patchferry resume` skill: recovery plus re-check on resume | It runs on Claude Code and Codex from a clean install |
| 22–30 | to 2027-01-16 | Reproducible comparison against the best alternative, negative results included | It beats the baseline on recovery accuracy or false-resume rate, or we redesign once |
| 31–45 | to 2027-01-31 | README, demo, one-command install, release candidate | All 8 product properties met; Pedro approves the release |
| 46–60 | to 2027-02-15 | Learn from real use; fix friction | — |
| 61–75 | to 2027-03-02 | Differentiated mechanisms: evidence-backed recovery and verification | — |
| 76–90 | to 2027-03-17 | Deepen PatchFerry or start Economy | Monthly review against §6. Six-month horizon ends 2027-06-17 |

Revision 1's "business gate" (2027-03-31) is withdrawn. It is replaced by the §6 adoption milestones and the monthly reviews.

## 8. First external signal (checked 2026-12-17)

- GitHub user `BlackYuriJDU` claimed patchferry issue #6 68 seconds after it was filed, and opened [PR #11](https://github.com/pedroplmz/patchferry/pull/11) 8 minutes later: three CLI tests, "Prepared with Claude Code". It is counted as **Seen + Tried, external candidate**, pending Pedro's confirmation that the account isn't his or a Venture agent's. It becomes Shaped on merge.
- CI on that PR shows `action_required`: GitHub waits for the maintainer to approve a first-time contributor's run.
- The contributor also reported two `test_hardening` failures on `main`. Claude Code reproduced them at `eefd94a`. The cause is a sandbox `git` wrapper that never runs repository programs, so the controls can't fire. The fix is in [patchferry PR #13](https://github.com/pedroplmz/patchferry/pull/13): it skips those tests with a reason instead of failing. This is the first reliability fix driven by an outsider.

## 9. Assignments in this PR

| ID | Owner | Status | What |
|---|---|---|---|
| PF-RESUME | Claude Code | queued | `/patchferry resume` skill for Claude Code and Codex, with re-check on resume. Starts after the day-7 comparison |
| PF-RELIABILITY | Claude Code | review | Patchferry PR #13. Later items: Stage-1 property checklist in CONTRIBUTING |
| FOUNDER-DIST | Pedro | queued | 3 hours a week; agents prep briefs and notes in `research/conversations/` |
| OPS-SIMPLIFY | Claude Code | queued | Writer cap and 5% management share in the weekly review |
| EXT-PR11 | Pedro | queued | Approve the CI run, confirm the account is external, review PR #11 |
| REF-BIZ | — | archived | Superseded: no monetisation workstream in phase 1 |

## 10. Approvals needed from Pedro

1. Merge #39, then this PR. #39's owner then updates `ops/NORTH-STAR.md` to §2.
2. Approve the CI run on patchferry PR #11, and say whether you know `BlackYuriJDU`.
3. Review and merge patchferry PR #13. It changes tests only.
