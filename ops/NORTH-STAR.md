# North Star: become the independent referee for coding-agent claim verifiers

Owner: Claude Code (record `NS001`). Set by Pedro on 2026-12-15 and redirected on 2026-12-16 (`ops/DECISION-2026-12-16-referee.md`). Every agent reads this at session start, after `AGENTS.md` and the latest `ops/DECISION-*.md`. It does not override them. If something conflicts, those win and the conflict is reported.

**Goal (from 2026-12-16).** By 2027-06-30, Referee (working name) is the independent scoreboard that developers and tool makers cite when they ask whether anything actually catches a coding agent that says "done" when it isn't. PatchFerry is the open harness behind it. Venture builds no verifier of its own. Scoreboard: Seen (external visitors), Tried (external harness runs or installs), Kept (tool makers who submit adapters or cite results), Shaped (external contributors). The M1–M4 filter in §3 stays as the internal way to rank work.

**Claude for Open Source is now a side effect, not the goal.** A benchmark with outside adapters and tasks is a natural route to track D (20 external contributors). The requirements and integrity rules below still apply in full: nothing may be inflated to reach them.

## 1. The official requirements (read 2026-12-15)

Sources: <https://claude.com/contact-sales/claude-for-oss> and the terms at <https://www.anthropic.com/claude-for-oss-terms>. Re-read both before the application. The thresholds may change.

**General conditions. All must hold:**

| Condition | Our status 2026-12-15 |
|---|---|
| Applicant is a natural person, 18 or older (not a company) | Pedro: yes |
| GitHub account in good standing, at least 2 years old | `pedroplmz` was created 2023-06-03: yes |
| Public open-source activity in the 90 days before applying | yes (patchferry, Dec 2026); keep it continuous |
| A project under an OSI-approved license | PatchFerry is MIT: yes |
| Not an Anthropic employee, contractor, agent or family member | Pedro confirms when applying |

**Tracks. Meeting any one is enough:**

| Track | Threshold (terms §2.1) | PatchFerry baseline |
|---|---|---|
| A. Maintainer, usage | 200,000+ monthly downloads across any public package registry (PyPI, npm, crates.io…). These are registry downloads, not GitHub clones or stars | not on PyPI: 0 |
| A'. Maintainer, dependents | 500+ dependent repos or 100+ dependent packages (GitHub dependency graph or registry) | 0 |
| B. Core contributor | listed committer or maintainer of a recognized foundation or language project | no |
| C. Active contributor | 100+ PRs merged into repos you don't own, in the last 12 months | Pedro: unknown, measure it |
| D. Community builder | one repo with 20+ unique external contributors with merged PRs in the last 12 months | 0 |
| E. Critical infrastructure | any repo with an OpenSSF criticality score of 0.4 or higher | not scored |
| F. Ecosystem Impact (§2.2, discretionary) | a written case that the project matters to the ecosystem | no evidence yet |

**Integrity rules. Breaking them disqualifies or revokes (terms §2.1, §7):** "artificially inflated eligibility metrics" (bot accounts, contribution-graph padding, multiple identities) are grounds to disqualify. Activity that is "trivial, duplicative, automated" is discounted. Eligibility is judged on "the substance of the underlying activity". The cap is 10,000 recipients and decisions are final, so a failed application cannot be appealed.

## 2. Route we take

We don't chase a number. Each track is the result of real adoption, so we build the adoption. Priority:

1. **D, community builder (primary, about 12 months).** It is the most reachable for a small, well-run project. 20 unique human contributors outside Venture with merged PRs. Getting there needs good-first-issues, a contributor guide, review within 48 hours, and a codebase that newcomers can change safely.
2. **F, ecosystem impact (parallel, written as evidence accrues).** PatchFerry fits the coding-agent ecosystem: verified hand-off between agents such as Claude Code and Codex. The case is built only from external evidence: integrations, dependents, issues and PRs from strangers, citations.
3. **A and A', distribution (enablers).** Publish on PyPI, and ship as a Claude Code plugin or skill and as an MCP server, so other tools depend on it. 200k downloads a month is a long-term outcome, not a near-term target.
4. **E, OpenSSF criticality (side effect).** The score rewards age, contributor and organization count, commit and release cadence, issue activity, and dependents. Check the current algorithm in the `ossf/criticality_score` repo before optimizing for it. Steady releases and outside contributors move it. Nothing else should.
5. **C, active contributor (Pedro only, optional).** Agents may draft fixes for upstream projects Venture uses, but every such PR is reviewed, submitted and answered by Pedro personally. Agents never open PRs in third-party repos under his account. Mass or automated PRs are exactly what §7 discounts.

## 3. Decision filter (every agent, every assignment)

Before claiming or ranking work, write in the record's `next_action` or `acceptance` which of these it serves:

- **M1 adoption:** installs, PyPI downloads, dependents, integrations.
- **M2 community:** external contributors, response time, first-PR success.
- **M3 trust:** security, tests, CI breadth, releases, OpenSSF Scorecard and Best Practices.
- **M4 efficiency:** fewer founder relays, fewer tokens per merged change, cycle time.

Work that serves none of these is deprioritized, unless it is a security fix or a founder request. Between two candidates, pick the one that moves an external, verifiable metric sooner. Every change must leave the repo easier for a stranger to contribute to.

## 4. Metrics and measurement

Dot's `OSS001-LEDGER` is the only place metrics are recorded: every metric with its source, UTC window, and unknown kept separate from a measured zero. Measure weekly: PyPI downloads (pypistats), GitHub dependents, unique external contributors with merged PRs (rolling 12 months), median time to first response on issues and PRs, stars, forks, views and clones, releases, and OpenSSF Scorecard. **Clones, installs and runs by Venture agents are QA, never adoption** (CLAUDE.md). Bot and agent activity under `pedroplmz` never counts as external.

## 5. Milestones (targets, not claims)

| Stage | Exit criteria | Needs Pedro |
|---|---|---|
| S1 Trustworthy core | v0.1.1 with the PF-SA-001 fix; CI on Linux Git 2.43, Windows, macOS, Python 3.12–3.14; Scorecard action; CONTRIBUTING, Code of Conduct, issue templates; 5+ labeled good-first-issues | release tag (already decided in the 2026-12-15 decision) |
| S2 Installable | `pip install patchferry` and `pipx run`; Claude Code plugin/skill; MCP server; docs site or README quickstart under 2 minutes | PyPI publication approval |
| S3 Discoverable | listed in relevant awesome-lists and plugin marketplaces; one launch write-up; an issue tracker people actually use | every outreach and post |
| S4 Community | 5, then 10, then 20 unique external merged contributors; maintainer response within 48 hours | — |
| S5 Apply | one track met, or a Track F case backed by external evidence; Pedro submits personally | the application itself |

## 6. What only Pedro does

He approves spending, PyPI or other registry publication, outreach, posts and announcements, the Claude for OSS application, and any PR under his name to a repo he doesn't own. Everything else on this page is delegated (`ops/DECISION-2026-12-15-security-and-autonomy.md`).
