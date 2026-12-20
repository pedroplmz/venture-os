# Grok: demand gaps / competitive intelligence, 2026-12-19 (as relayed)

Source: pasted by Pedro into the Venture OS project thread on 2026-12-19T22:06Z. Committed under `ops/DECISION-2026-12-19-focus.md` §3.5. Claims are Grok's and are checked in `ops/INTAKE-2026-12-19-research.md`. The report cites no URLs; formatting was normalised to Markdown, wording unchanged.

---

**Daily Competitive Intelligence Report — 19 December 2026.** Venture Ecosystem | Agent Skills, coding-agent workflows, open distribution (skills.sh, GitHub, PyPI)

## Ecosystem Snapshot

Agent Skills (SKILL.md open standard, now under Linux Foundation AAIF) is the dominant packaging format across Claude Code, Codex, Cursor, Gemini CLI, VS Code/Copilot, and 70+ platforms. skills.sh (Vercel) remains the primary discovery/install surface; top skills by installs include find-skills, agent-browser, grill-me / mattpocock packs, Anthropic's official set, gstack, and design-focused packs.

Fast-growing related tools (star velocity / recent attention): Orca (fleet of coding agents on user-owned subscriptions), Hyperframes, Ponytail (minimal-code discipline), Graphify / Understand Anything (codebase knowledge graphs), claude-mem / persistent memory packs, ECC and DeepSeek Harness.

Production blockers (LangChain 2027 State of Agent Engineering survey + Temporal / RedMonk / HFS data): security & compliance now #1 (33%, doubled YoY), verification/trust of agent output, cost attribution, state tracking/debugging, data readiness and integration. Skills themselves carry elevated risk (scripts + permissions; community audits flag double-digit percentages with injection or over-privileged scopes).

## Three Strongest Validated Gaps

### 1. Verified, evidence-carrying task handoff / checkpoint for interrupted or multi-agent coding work

- Target user/workflow: Solo developers or small teams running coding agents (Claude Code, Codex, Cursor, etc.) who pause mid-task, switch machines/agents, or hand work between agents/humans. Need an exact Git state + acceptance criteria + test reports + next-action scope that survives interruption without silent drift.
- Existing solutions: PatchFerry (Python CLI, verified Git object IDs, linear history, SQLite ownership/lease, criterion IDs, test reports as data); Ferry (cross-platform agent package movement: identity, skills, tools, permissions); gstack / mattpocock-style review skills; basic git + PR templates.
- Unmet requirement: Lightweight, agent-native (SKILL.md + optional scripts) checkpoint that agents can create/claim/resume without human ceremony, with machine-checkable evidence (tests, diffs, criteria status) and hard isolation of ownership so concurrent agents cannot overwrite.
- Evidence: High review-time and trust deficits (JetBrains/Sonar data); Temporal survey ranks state tracking #1 blocker; PatchFerry's own threat model and design already surface the exact failure modes (non-linear history, unscoped writes, untrusted checkouts). Independent user complaints about "agent left the repo in a mess" are widespread in agent Discord/forums.
- Why unsolved: Native platforms optimize for continuous sessions; skills focus on planning/coding/review but rarely on durable, verifiable suspension/resumption; most memory solutions are soft (embeddings or session logs) rather than Git-enforced.
- Venture mechanism: Agent Skill + thin CLI that wraps/extends PatchFerry patterns (or ships as the skill itself).
- Technical differentiation: Enforced Git invariants + criterion set immutability + generation/ownership in a single transaction; agents produce and consume the same JSON artifact.
- Simplest useful implementation: SKILL.md that triggers on "pause / handoff / resume task", writes/reads a checkpoint JSON + SQLite side-car, runs the existing PatchFerry validation path, and surfaces a one-line status + next-action for the receiving agent.
- Falsifiable acceptance criteria: (a) Agent A creates checkpoint after failing tests; Agent B on clean checkout claims it, reproduces the exact failure, fixes, and finishes with both criteria green and linear history; (b) concurrent claim by third agent is rejected; (c) install via npx skills add or equivalent works on Claude Code + Codex.
- Benchmark: Reproduce the public PatchFerry demo + 5 realistic interrupted PR scenarios; measure time-to-reproducible-state vs manual git + notes.
- Distribution: skills.sh + GitHub + optional PyPI wrapper; immediate value on first interrupted task.
- Obsolescence risk: Medium — native harnesses could add session checkpoints, but Git-level verification + criterion contracts are unlikely to be first-class soon.

### 2. Lightweight, install-time skill security & permission auditor

- Target: Any developer installing third-party skills (especially those with scripts/).
- Existing: SkillSpector (scores skills), Snyk-style scans mentioned in community reports, manual inspection of SKILL.md + scripts.
- Unmet: Fast, offline/local, open-source scorer that runs as a skill or pre-install hook, flags over-privileged scopes, prompt-injection patterns, and network/file-system side effects, and produces a human + agent-readable report before the skill is loaded.
- Evidence: Public audits report >13% of community skills with risky scopes or injection vectors; install numbers are in the millions while official/verified packs remain a tiny fraction of the long tail.
- Why unsolved: Registries optimize for discovery velocity; most scanners are heavyweight or cloud-only; agents themselves cannot be trusted to self-audit.
- Venture path: Small Agent Skill that wraps static analysis + heuristic checks, optionally calls SkillSpector or equivalent, and blocks or warns.
- Differentiation: Runs inside the agent's own context window budget and produces evidence the next skill/review step can consume.
- Simplest implementation: SKILL.md + Python/JS script that parses frontmatter + scripts/, emits a JSON risk report, and recommends install/deny.
- Acceptance: On a corpus of 50 known-bad + 50 clean skills, true-positive rate ≥80% on high-severity issues with <5 s average runtime.
- Distribution: skills.sh "security" category; high virality via fear of supply-chain risk.
- Obsolescence: Medium-high if skills.sh or Anthropic ships first-party scoring; still valuable as open, portable layer.

### 3. Structured evidence / "receipt" generation for agent-produced code

- Target: Developers who must review or merge agent PRs and need more than a summary.
- Existing: gstack (review + browser QA + evidence), mattpocock planning/TDD skills, Sonar/CodeQL, manual test logs.
- Unmet: Canonical, machine-readable receipt (criteria status, test commands + outcomes, key diffs, assumptions) that is produced by the coding skill itself and consumed by review/PR skills or human dashboards.
- Evidence: RedMonk "receipts not summaries"; 58% of AI users spend more time reviewing; low confidence in production quality detection.
- Why unsolved: Skills are optimized for generation; evidence is an afterthought bolted on by separate review skills.
- Venture path: Small composable skill (or extension of existing planning skills) that forces every build/test step to emit a receipt artifact.
- Simplest: SKILL.md that, on "implement ticket X", requires writing a RECEIPT.md / JSON with fixed schema before claiming done.
- Acceptance: Agent claiming "done" without a valid receipt is rejected by a paired review skill 100% of the time in controlled runs.
- Distribution: Bundle with popular planning packs; immediate value on first PR.
- Obsolescence: Lower — native platforms may improve logging but rarely enforce structured, portable receipts across tools.

## Competitor / Ecosystem Development to Monitor

Orca (stablyai/orca) — rapid star growth for running fleets of coding agents on the user's own subscriptions (Claude Code, Codex, Grok, etc.), with worktrees, diffs, browser, and CLI. Directly competes with multi-agent orchestration needs and could absorb or obsolete simple handoff tools if it adds durable, verified checkpoints. Also watch Anthropic's "Skills from MCP servers" GA and any first-party skills.sh security surface.

## Recommended Action

Extend / productize the verified handoff pattern (Gap 1) as an Agent Skill + optional thin CLI. This is the highest-fit opportunity for Venture:

- Directly complements existing PatchFerry work.
- Solves a documented, high-frequency pain (state + interruption + trust).
- Small surface area → measurable improvement in <1 week of focused work.
- Native distribution via skills.sh / GitHub; users feel value on the first interrupted task.
- Contributes durable infrastructure capability (Git-enforced contracts) rather than another prompt pack.

Minimal technical specification:

- SKILL.md with clear trigger phrases ("create checkpoint", "hand off task", "resume from checkpoint").
- Schema: branch + full commit OID, base OID, directory scope, ordered criterion IDs + status, optional test report JSON, next-action string, ownership token.
- Validation: linear history from base, scope confinement, claim/lease via SQLite (or pure file lock for zero-dep variant), immutable criterion set.
- Agent contract: producing agent must leave clean tree + valid checkpoint; receiving agent must re-validate before any write.
- Packaging: pure Python or Node for broad agent compatibility; no network required for core path.

Go / No-Go criteria:

- Go if: (1) 3 independent developers/agents can successfully hand off a real failing test → fix cycle with zero manual Git surgery; (2) concurrent claim is deterministically rejected; (3) install + first use <2 minutes on Claude Code or Codex; (4) receipt/criteria data is consumable by at least one popular review skill.
- No-Go / pivot if: native harnesses ship equivalent Git-level checkpoints within 60 days, or user testing shows agents ignore the skill >50% of the time without stronger enforcement hooks.

Reasons the recommendation could be wrong:

- Agents may prefer soft memory (embeddings / session logs) over strict Git contracts, reducing adoption.
- Orca or a major harness could absorb the use-case faster than a skill can distribute.
- Security-conscious teams may refuse any skill that touches Git ownership, preferring pure human process.
- The simplest useful version may still feel too heavy compared with "just leave a note in the PR".

Evaluation of the five response options:

- Build standalone tool → viable but slower distribution than a skill.
- Create an Agent Skill → preferred (fastest path to users and ecosystem feedback).
- Extend existing Venture project (PatchFerry) → strongly recommended as the implementation vehicle.
- Contribute upstream → possible later (e.g., to skills.sh tooling or a popular planning pack) once the contract is proven.
- Do nothing → insufficient; the gap is real, documented, and aligned with Venture's stated focus.

This report prioritizes opportunities with independent user evidence, small implementable surface, immediate experiential value, and distribution through existing skill ecosystems. No superiority claims are made without comparative data.
