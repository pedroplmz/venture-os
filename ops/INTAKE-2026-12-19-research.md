# Research intake · 2026-12-19 · Muse, Grok and Dot

**Status: sections 2, 6 and 8 adopted by Pedro (2026-12-19/20); the rest is the analysis behind them.** Pedro asked on 2026-12-19 (project thread, 22:06 UTC) to analyse three research reports and fold what makes sense into the strategy. This file records what was checked, what changes inside the existing 30-day focus (`ops/DECISION-2026-12-19-focus.md`), and what needs his call. It does not change the allocation, the targets or the Referee pause. Assignment: `INTEL-INTAKE`. Raw reports: `ops/intake/2026-12-19/`.

## Bottom line

1. **No new product.** All three reports point at problems Venture already works on, and the focus decision holds new speculative launches at 0 until 2027-01-18. Muse's `agent-config-audit` is the strongest new idea, and the recommendation is **no-go now, re-check on 2027-01-18** (section 4).
2. **The most useful finding is Dot's Headless Studio item, read in full.** Roblox's own post says headless Studio disables `ChangeHistoryService`, so agent edits made there **cannot be undone**. That is the exact failure Last Playable exists for, on Roblox's newest surface. It strengthens the Last Playable bet and shapes its experiment.
3. **The PatchFerry milestone gets sharper acceptance, not a new direction.** Grok's go/no-go criteria and Dot's "beat a good manual handoff" comparator become the bar for the core flow.
4. **Prompt-only rules don't transfer** (Dot's preprint, Muse's signal 4). Every reliability claim Venture makes uses a held-out variant and a deterministic check.
5. **Too many research feeds.** There are now four daily research streams (Claude's demand agents, Muse, Grok, Dot) against a 10% research budget. One signal ledger, one daily brief (section 6).

## 1. What was checked (operating law 1)

Checked 2026-12-19 between 22:10 and 22:40 UTC from a Claude Code session. "Verified" means the primary page was read and says what the report claims. "Reported" means not checked or not reachable. "Wrong" means the primary source says something different.

| # | Source | Claim | Result | Evidence |
|---|---|---|---|---|
| M1a | Muse | hermitd PR #2039 shows drifted AGENTS.md/CLAUDE.md, 2026-12-19 | **Reported** | github.com page rate-limited by the fetch service twice; not read |
| M1b | Muse | CVE-2026-150232, deny rules bypassed via shell quoting, 2026-12-15 | **Wrong or unconfirmed ID.** No record found for that ID. The documented Claude Code deny-rule bypass is CVE-2026-25724 (long subcommand chains, not quoting), disclosed earlier in 2026 | web search for the exact ID returned nothing; osv.dev and advisories.gitlab.com list CVE-2026-25724 |
| M1c | Muse | claude-code #114391 is permission friction | **Verified.** Opened 2026-12-06: variable-assignment prefixes trigger needless approval prompts | https://github.com/anthropics/claude-code/issues/114391 |
| M1d | Muse | #118292, #118646 | Reported | not fetched |
| M2 | Muse | 33,596 agent PRs; cross-agent conflict 41.7% vs 19.8% intra | **Verified numbers, but not new:** arXiv 2607.04697, submitted 2026-07-06, 747 co-active pairs. The abstract has **no** semantic-conflict data; "cents-vs-dollars, `$NaN`" is from somewhere else and stays reported | https://arxiv.org/abs/2607.04697 |
| M4 | Muse | 3,787 blocked tool calls in seven weeks, one developer | Reported | no source given; search did not find it |
| M5 | Muse | Unity MCP 75 issues across three servers; Roblox MCP wrong-place writes | Reported | not checked (Unity is outside both streams) |
| G0a | Grok | Agent Skills is under the Linux Foundation AAIF | **Verified** (donated 2026-10-27) | https://aaif.io/projects/agent-skills |
| G0b | Grok | LangChain 2027 State of Agent Engineering: security #1 at 33% | Report exists; the 33% figure is reported | https://langchain.com/state-of-agent-engineering |
| G1 | Grok | PatchFerry description (Git OIDs, SQLite lease, criterion IDs) | **Verified accurate** against the README | patchferry `main` 652676d README lines 3–5, 52–53 |
| G1b | Grok | Handoff with verification is "unsolved" | **Partly contradicted.** PR #46 found 8 existing transfer tools; none describe re-checking state. The gap is verification after transfer, not transfer | venture-os PR #46, `research/pf-resume/BASELINES-AND-SPEC.md` |
| G2 | Grok | ">13% of community skills" risky | **Verified, but dated:** Snyk ToxicSkills, 2026-02-05, 3,984 skills, 13.4% critical (ClawHub and skills.sh) | https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/ |
| G3 | Grok | "58% spend more time reviewing", JetBrains/Sonar data, Discord complaints | Reported | Grok cites no URLs |
| G4 | Grok | Orca (stablyai/orca) runs fleets of CLI agents | **Verified.** README mentions parallel worktrees, diff review and orchestration; it describes **no** checkpoints, cross-agent handoff or verification of agent claims | https://raw.githubusercontent.com/stablyai/orca/HEAD/README.md (read 2026-12-19) |
| D1 | Dot | Roblox Headless Studio MCP early access, 2026-12-18 | **Verified**, plus a detail Dot left out: Windows and macOS only, gated by survey, **ChangeHistoryService disabled (no undo)**, no Linux, no CI mentioned | https://devforum.roblox.com/t/early-access-program-headless-roblox-studio-mcp/5038555 |
| D2 | Dot | GPT-6.3 Astra persistent mode; $8 / $0.40 / $40 per M tokens | Consistent across several secondary sources; openai.com not read | e.g. https://tech-insider.org/gpt-6-3-astra-24-hour-persistent-mode-same-8-40-api-price/ |
| D3 | Dot | Claude Code 2.1.353 (2026-12-18): MCP-served skills GA | **Verified**: "Skills from MCP servers are now generally available" | https://code.claude.com/docs/en/changelog |
| D3b | Dot | Copilot CLI v1.0.128 portable hooks/skills; Codex 0.179.0 | Reported | github.com releases not reachable from this session |
| D4 | Dot | arXiv 2612.27948: a rule stopped a failure but did not transfer to a held-out task | **Verified.** Submitted 2026-12-17; violations 6/6 → 0/6 on the incident task, still 6/6 held-out; primary hypothesis not established | https://arxiv.org/abs/2612.27948 |
| D5 | Dot | An independent maintainer reran PatchFerry and tested the JSON diagnostic | **Verified the comment exists** (2026-12-19T00:46Z, patchferry PR #15). It followed Pedro sharing a reproduction in that maintainer's repository, so it was prompted, not organic. One Tried candidate; OSS001 classifies it | https://github.com/pedroplmz/patchferry/pull/15#issuecomment-7857712201 |

## 2. What changes (inside the current focus)

Each item names the assignment that owns it. This record does not edit other owners' records; it hands off through `INTEL-INTAKE.next_action` and a comment on the owner's PR or issue.

**Last Playable (GAME001, 35%).**
- Add Dot's experiment design to the planned Studio test: same synthetic obby; Last Playable vs a named native local save; blind-scored fresh reopen and Play, lost work, interventions; time checkpointing separately from recovery; Roblox Version History in its own Roblox-saved fixture.
- Add one test case from the headless finding: an agent edit made with undo unavailable, then recovery. If Pedro is admitted to the headless program, it becomes a fourth arm. Applying is Pedro's account action; nothing waits on it.
- Add Muse's "wrong-place write / silent script corruption" as a scenario in the same fixture set (still a single practitioner source, so it is a test case, not evidence).
- Kill rule, from Dot and already implied by the focus decision: if Last Playable does not beat native recovery on that blind score, it is not marketed as an improvement and the 35% is reconsidered at the 2027-01-18 review.

**PatchFerry core flow (55%; PF-RESUME and the core-flow thread).**
- Comparator: a good manual handoff note (Dot) and the 8 transfer tools from PR #46. "Demonstrable advantage" means beating the manual note on time to a reproducible state and on contradicted claims caught.
- Go/no-go for the core flow, adapted from Grok: (1) three independent developers complete a failing-test → fix handoff with no manual Git surgery; (2) a concurrent claim is rejected deterministically (already true, `README.md` line 53); (3) install plus first use under 2 minutes on Claude Code or Codex. **Pivot signal:** a native harness ships cross-vendor, Git-verified checkpoints, or agents ignore the skill more than half the time without a hook.
- Distribution (Dot, Grok): ship one local skill and smoke-test discovery, invocation and permissions in two clients (Claude Code and Codex). MCP-served skills are GA, so no registry or installer work. This keeps `OSS-MARKETPLACE` queued and lower priority.
- Grok's Gap 3 (receipts) is the PatchFerry resume report already specified in PR #46, not a separate product. The 2026-12-16 prior-art hunt (PR #37) found the generic receipts gap closed.

**Research method (all streams).**
- From Dot's preprint and Muse's signal 4: no reliability claim without a held-out variant and a deterministic check. Prompt or skill text alone is never counted as an enforcement gain. This supports PatchFerry's design (Git and SQLite checks, not instructions).

**Competitor watch (research, 10%).**
- Add Orca. Trigger to re-assess: Orca ships durable checkpoints or cross-agent handoff with re-checking.
- Add native recovery inside one vendor (Codex persistent mode and resume, Cursor multiplayer). It shrinks single-vendor resume and leaves cross-vendor recovery open, which is where PatchFerry sits.

## 3. Signals already covered (deduped)

- Muse 3 (false completion claims) = `GAP-002` in `research/demand/opportunities.md` (PR #52). No new record.
- Grok 1 (verified handoff) = the PatchFerry 55% milestone. It is a confirmation, but **not independent**: its PatchFerry description matches our README closely, so Grok read our materials.

## 4. Parked, with a go/no-go

| Idea | Source | Recommendation | Why | Re-check |
|---|---|---|---|---|
| `agent-config-audit` (read-only CLI + skill for instruction-file drift, hooks, MCP config, deny-bypass patterns) | Muse | **No-go now.** | Breaks the 0-new-launches target. Its evidence is thinner than presented: the CVE ID is wrong, the same-day PR is unread, two of three issues unchecked. The one verified problem (permission friction, #114391) sits inside the client's own permission parser, where a vendor fix would remove the need. Not checked: existing linters for AGENTS.md/CLAUDE.md, which would be the first kill test | 2027-01-18 focus review. Go only if a prior-art check finds no maintained open tool, 2+ verified dated reports from different repos, and a writer slot frees up |
| Parallel-agent merge-risk preflight | Muse | **No-go now.** | The study is real but from July 2026, and textual conflicts are already handled by worktree tools and orchestrators such as Orca. Semantic-conflict evidence is unverified | 2027-01-18, only with verified semantic-conflict data |
| Unity MCP mutation idempotency | Muse | **Reject.** | Outside both streams; unverified | — |
| Skill security auditor | Grok | **Reject.** | Crowded (Snyk, SkillSpector and others named in the report itself); its key statistic is ten months old; it is a verifier-shaped product outside the focus | — |

## 5. Rejected claims and framing

- Muse's CVE-2026-150232: treat as an error until a record is produced. Nothing may cite it.
- Grok's unsourced numbers (58% reviewing, JetBrains/Sonar, Discord complaints): stay reported. Grok reports are not evidence until they carry URLs.
- Dot's pricing, Mistral and Anthropic policy items: no change, as Dot itself concluded.

## 6. Research operations (adopted by Pedro, 2026-12-20 01:17 UTC)

**Decided:** Pedro answered "yes for all" to the project-chat summary that recommended one brief instead of four (project thread, 2026-12-20T01:17Z). The four points below are now the rule.

Four daily feeds now exist: Claude's demand-miner and demand-gaps (`DEMAND-DAILY`, PRs #51 and #52, 05:37), Dot (19:00), Muse (from 2026-12-20, 10:42) and Grok. Research has 10% of capacity and the focus target for founder relays is 0.

Recommended:
1. **One signal ledger.** `research/demand/signals.jsonl` (PR #51) stays the only store. Muse and Grok output is imported there with its origin key, so a repost never double-counts. Claude's daily run does the import from project files.
2. **One brief a day** for Pedro, not four.
3. **Muse stays daily only if it reads `signals.jsonl` first** and reports only new origins; otherwise weekly. **Grok goes weekly** until it cites URLs. **Dot stays daily** on technology moves; its "skip quiet days" rule is right.
4. Every research claim follows the verified/reported labels above.

## 7. Contribution by source

| Source | Most useful contribution | Incorporated | Rejected or parked |
|---|---|---|---|
| **Dot** | Headless Studio (no undo) and a concrete blind-scored experiment for Last Playable; the transfer preprint; MCP-served skills GA | Experiment design, headless no-undo test case, kill rule, held-out-variant rule, two-client skill smoke test | Nothing material; pricing and policy items were already "no change" |
| **Muse** | Breadth of dated pain signals; a well-scoped audit idea with a falsifiable gate | Wrong-place-write scenario for Last Playable; mechanical-enforcement principle; dedupe of false-completion signal | `agent-config-audit` and merge preflight parked (no-go now); Unity rejected; CVE ID wrong |
| **Grok** | Clear go/no-go and pivot criteria for the handoff flow; Orca as a competitor to watch | Core-flow go/no-go, Orca on the watch list, receipts folded into the PatchFerry resume report | Skill security auditor rejected; most numbers unsourced; its main "gap" is PatchFerry itself, so it is not independent confirmation |

## 8. Addendum 22:20 UTC: Pedro chose "Build v0 now"; the prior-art check comes back negative

Pedro picked "Build v0 now" for `agent-config-audit` on 2026-12-19 at 22:14 UTC. Before any code was written, the prior-art check that section 4 named as the first kill test was run. Open tools already cover most of the v0 scope:

| Tool | Licence | Covers | Source (read 2026-12-19) |
|---|---|---|---|
| ctxlint (YawLabs) | MIT, npm, v0.27.2 | Instruction files for 16 agents (CLAUDE.md, AGENTS.md, Cursor, Copilot, Gemini, Windsurf…), **contradictions between files** ("use Jest" vs "use Vitest"), MCP config with hardcoded keys and cross-client inconsistency, secrets in context files, dead hooks | https://raw.githubusercontent.com/YawLabs/ctxlint/HEAD/README.md |
| AgentShield | MIT, about 1.4k stars | Claude Code `.claude/`: secrets, 17 permission rules (`Bash(*)`, skip-permissions), 40 hook rules (injection, exfiltration), 49 MCP rules (`npx -y`, hardcoded tokens), 41 instruction rules; light adapters for Codex, Gemini and others | https://github.com/affaan-m/agentshield |
| audr | FSL-1.1-MIT | Claude Code, Cursor, Codex, Windsurf: hook shell RCE, permission allowlists, Codex `approval_policy`, MCP plaintext keys and unpinned `npx` | https://github.com/harshmaur/audr |
| clauditor | Apache-2.0, 0.5.5 | Claude Code settings: bypass mode, deny rules, managed settings | https://pypi.org/project/clauditor/ |

Also seen but not read: instruction-lint (PyPI), agentlint, ailint, Codacy agentlinter.

**What is left uncovered:** none of the pages read says it checks whether a deny rule actually holds against known bypass shapes (compound commands, `env`/`command` prefixes, subshells, variable indirection, long chains as in CVE-2026-25724). AgentShield explicitly lists deny rules as "recognized defenses" and never penalises them. That narrow residue is a claim-versus-evidence check ("this rule says curl is blocked; these variants are not"), which fits Venture's thesis. It is unproven demand: one verified issue (#114391) is about friction, not bypass.

**Recommendation:** do not build the full v0, because it would duplicate ctxlint and AgentShield. Pedro decides between archiving it as a negative result and a narrow deny-rule effectiveness check.

**Decided by Pedro on 2026-12-19 at 22:40 UTC: archive `agent-config-audit` as a negative result.** No code was written. Ledger record `CONFIG-AUDIT` is `archived` with this evidence. Reopening needs a Pedro decision and new evidence: verified demand for deny-rule effectiveness checks that the tools above don't meet.
