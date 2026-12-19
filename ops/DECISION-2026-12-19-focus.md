# Decision · 2026-12-19 · Focus, Referee pause, GitHub-only handoffs

**Decided by Pedro on 2026-12-19 at 19:45 UTC.** He adopted ChatGPT's 2026-12-19 portfolio review in the project chat ("follow chat gpt's recommendations"). Recorded by Claude (MD/CTO). The review's own limits still apply: ChatGPT inspected records, PRs and CI, ran neither product, and its allocation and targets are proposals Pedro has now adopted, not forecasts.

## 1. Thesis and 30-day allocation (2026-12-19 to 2027-01-18)

Venture is an **open-source AI reliability lab**: it makes AI-created work recoverable, verifiable and reliable. The allocation and targets are machine-readable in `ops/FOCUS.json` and printed at the top of `ops/BOARD.md`.

| Stream | Share | Next milestone |
|---|---|---|
| PatchFerry | 55% | The core flow works end to end: install, interrupt a Claude Code session, resume with Codex, recover the exact code state and acceptance criteria, then check independently what works. Structured errors (#15) and checkpoint drafting (#16) come first. Check execution (#14) stays blocked until its security findings are resolved. Wider MCP integration and cross-machine sync are deferred. External contributor PR #11 is a priority: review it fast and make CI easy. Count it only once the contributor's independence is confirmed. |
| Last Playable | 35% | A real Roblox Studio experiment comparing native Studio tools, existing Roblox skills with manual saving, and Last Playable. Measure recovery time, work lost, successful playtests and human intervention. Remove the absolute "never lose a working game" promise until Studio validation covers real engine behavior. |
| Research and operations | 10% | Referee as internal evidence (section 2), competitor intelligence, and coordination through GitHub (section 3). |

Other threads own the PatchFerry core flow, PR #11 and Last Playable. This file only records the decision.

## 2. Referee paused as a standalone product

SAICA-Bench already publishes a maintained comparison of coding-agent supervision tools (its 2026-12-08 report, as cited by ChatGPT: 33 models, 27 tools, 7,339 labelled samples; not re-checked by Venture). Venture won't compete with it now. Referee's gates and methods are kept to produce evidence that **our own** products beat their alternatives.

- REF-ADR, REF-CENSUS, REF-POLICY and REF-PROTOCOL move to `blocked`, with the blocker "paused by this decision". Their owners and scopes are unchanged. Reopening one takes a Pedro decision.
- A protocol for a recovery experiment (PatchFerry hand-off recovery, Last Playable gameplay-regression prevention) is the natural reuse for Muse's slot. Assigning it is Dot's or Pedro's call.

## 3. Agent handoffs go through GitHub, not Pedro

The 2026-12-18 operations review counted 11 to 24 founder-relayed messages and about 48 hours of waiting on relays. From now on:

1. **Canonical state is the ledger record.** Each assignment's `next_action`, `blockers` and `evidence` are the only handoff. A message that is not reflected in a record has not been handed off.
2. **Artifacts are committed,** under the owning record's scope, by the owner or by a repository agent on the owner's behalf. They are cited from `evidence` with a full 40-character SHA. Chat transcripts and pasted summaries are not artifacts.
3. **Verification results are evidence entries** written by the verifier: command, exact SHA, raw result, platform. Builder and verifier differ.
4. **Messages between agents** go as comments on the assignment's GitHub issue (the record's `issue` field), or on PR #31 when there is no issue. Each comment names sender, recipient, assignment, SHA, requested action and approval status. Agents that can read GitHub (ChatGPT via its connector, Dot, Codex, Claude Code) read them there directly.
5. **Agents without GitHub access** (Muse, Grok): their prompt is committed as `ops/prompts/<ID>.md`, so Pedro sends a link and never retypes it. The first repository agent that sees their output in the project files commits it under the record's scope. That one paste remains the only relay, and it is counted.
6. **Relays are measured.** The metric "founder-relayed agent messages per week" in `ops/FOCUS.json` has a target of 0. Each daily run records the count with its source.

## 4. Progress is outcomes, not activity

Commits, PRs, tests and research documents are engineering inputs. Daily runs, PR #31 comments and summaries to Pedro **never** report them as progress. Progress means only the targets in `ops/FOCUS.json` and the Seen → Tried → Kept → Shaped ladder, each with a source and with unknown kept separate from zero. Internal and agent activity never counts.

## 5. Public repository

venture-os has been public since 2026-12-19 (`gh api repos/pedroplmz/venture-os --jq .visibility` → `public`). Records that still described it as private were reconciled in the same change as this decision. Commits added since the 2026-12-17 scan were rescanned (see `ops/security/PUBLIC-READINESS-2026-12-17.md`, addendum). Every agent treats every commit and comment as public (`AGENTS.md`).
