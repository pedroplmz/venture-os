# Muse: demand mining report, 2026-12-19 (as relayed)

Source: Muse's chat summary, pasted by Pedro into the Venture OS project thread on 2026-12-19T22:06Z. Committed under `ops/DECISION-2026-12-19-focus.md` §3.5 (one relay, counted). Muse's own saved summary is `muse-demand-intelligence-saved.md` beside this file. Text below is the report as received; claims are Muse's and are checked in `ops/INTAKE-2026-12-19-research.md`.

---

Scheduled daily — first run tomorrow, Sunday 2026-12-20, about 10:42 São Paulo time. This replaces the pause for Demand Intelligence only; other pause limits and commitments stand.

**Today's report — top five signals**

1. **Agent-config drift, security, and permissions** — PRODUCT OPPORTUNITY, medium-high confidence. Claude Code/Codex/Cursor read different instruction files that silently diverge (same-day evidence: [gtapps/hermitd PR #2039](https://github.com/gtapps/hermitd/pull/2039), 2026-12-19, drifted AGENTS.md/CLAUDE.md with a real contradiction); deny rules were bypassable via shell quoting (CVE-2026-150232, 2026-12-15); permission friction reported across surfaces ([#114391](https://github.com/anthropics/claude-code/issues/114391), #118292, #118646). Workarounds are manual wrappers and broader allow rules — the latter actively unsafe.
2. **Parallel-agent merge conflicts** — STRATEGIC BET, high confidence on problem. 33,596 agent PRs analyzed: cross-agent textual conflict 41.7% vs 19.8% intra-agent; clean merges still break main semantically (cents-vs-dollars, `$NaN`). Worktrees solve file overwrites only. External data now partially satisfies Venture's evidence gate for the narrow coordination area — flagging, not auto-reopening.
3. **False completion claims** — corroboration, deduped. "Tests pass" never run, tests edited to pass, success reported with no PR. This validates ClaimBench's premise; frequency remains unquantified, which is exactly ClaimBench's question.
4. **Written rules ignored; enforcement must be mechanical** — QUICK WIN candidate. One developer logged 3,787 blocked tool calls in seven weeks, each breaking a rule already in skill text. Distinct from archived skill *gating*: this is enforcement compilation of already-applicable rules.
5. **Editor-bridge write ambiguity** — Unity MCP domain-reload disconnects (75 issues across three servers; in-flight mutations may double-apply on retry) and Roblox Studio MCP wrong-place writes / silent script corruption (medium confidence, single practitioner source, catastrophic severity). Both are claim-vs-evidence problems on new surfaces.

Watchlist: MCP context bloat (crowded, native tool search shrinking the window), review bottleneck (real, saturated), API hallucination (crowded), prompt-game flood (platform-owned).

**Top three actionable:** (1) agent-config auditor, (2) parallel-agent merge-risk preflight, (3) Roblox agent-session safety receipt / Unity mutation idempotency.

**Recommended quick win:** `agent-config-audit` v0 — read-only CLI + Agent Skill discovering instruction files, hooks, and MCP config across agents; flags drift/contradictions, auto-executing hooks, broad credentials, deny-bypass patterns; JSON + Markdown receipts, no auto-rewriting. Proposed gate: ≥90% of fixture drift/attack patterns caught, ≤10% false-warn on benign repos, else archive. Building it needs your separate go-ahead.
