# OSS001 · Venture distribution and adoption ledger

**Private operations.** Owner: Venturing. Review engineering readiness with Codex, research artifacts with Muse, and distribution leads with Grok when verified handoffs are available. Do not start duplicate provider tasks or send data externally. This branch is the canonical ledger; no main merge or public write is necessary for tracking.

## Release-to-adoption pipeline

1. **Intake** all validated software, skills, datasets, benchmarks and research resources: owner, exact revision/digest, audience, license, independent result, and one useful workflow.
2. **Verify** install/reproduction, provenance, release scope and independent review. Select channels for this asset; start with one runnable quickstart. Research assets may ship as versioned archives rather than packages.
3. **Publish only with scoped founder approval.** Record official version, UTC release date, exact revision, canonical URL and channel. TestPyPI, public listings, submissions, integrations and outreach are not implied approvals.
4. **Measure** baseline, first successful use, retained use and verified downstream dependencies independently. Select one low-cost experiment per week and stop when it adds no learning.
5. **Capacity** check official program criteria on a rolling seven-day cadence and before application. Draft only when evidence supports a legitimate route; never submit without approval.

## Inventory and first observations

Observation time (UTC): 2026-12-15T13:41:53.108Z

| Asset / metric | Observation | Source, period, caveat |
|---|---|---|
| PatchFerry GitHub release | **v0.1.1**, tag `b7e562338e49a17356a0727d9b7e1b97d026b5c7` | [GitHub release](https://github.com/pedroplmz/patchferry/releases/tag/v0.1.1); supersedes v0.1.0. The 0.2 RC is private. |
| Public registry package versions | **PatchFerry 0.1.1** | [PyPI release](https://pypi.org/project/patchferry/0.1.1/) and [successful publish run](https://github.com/pedroplmz/patchferry/actions/runs/49956475386); verified Dec 17 UTC. The published wheel and sdist SHA-256 values match the reviewed manifest values reported in [PR #31](https://github.com/pedroplmz/venture-os/pull/31#issuecomment-7792533371). |
| Monthly public package downloads | **Unknown** | No verified registry series. Use [registry data](https://packaging.python.org/en/latest/guides/analyzing-pypi-package-downloads/) with exact package ID and fixed UTC calendar month; separately record trailing 30 days only if a program accepts that window. GitHub release assets, site visits, clones, skill installs and private QA are separate. |
| GitHub views / unique visitors | **0 / 0 reported in the trailing 14-day window on Dec 15; daily series unknown** | [Summary-only checkpoint](traffic/patchferry/2026-12-15-summary.json), copied from an authenticated maintainer read; exact capture time and raw daily rows are unavailable. |
| GitHub full clones / unique cloners | **0 / 0 reported in the trailing 14-day window on Dec 15; daily series unknown** | Same [summary-only checkpoint](traffic/patchferry/2026-12-15-summary.json). Do not infer installs, downloads or external use from clones. |
| Agent Skill installations | **Unknown** | No verified directory telemetry series; private skill smoke tests excluded. Manual installs may not be observable. |
| Genuine external dependent repos | **None verified; true count unknown** | Require independent public repository and a pinned manifest/lockfile or linked workflow. Deduplicate forks, owned demos, mirrors and artificial/self dependencies. |
| Genuine external dependent packages | **None verified; true count unknown** | Track unique independent published package names and pinned source evidence separately from repo dependents. |
| External contributors | **0 observed matched merged PRs** | Public [merged PR search](https://github.com/pedroplmz/patchferry/pulls?q=is%3Apr+is%3Amerged) returned none; this is observed PR scope, not proof of all contribution activity. Track substantive merged external PRs and deduplicated contributor identities separately over trailing 12 months. |
| Independent use reports | **None verified** | Confirm non-founder developer, version, real workflow and repeat report/date or evidence link. No unsolicited outreach. |
| Distribution | **GitHub and PyPI live** | Registry publication is not external use. Internal install checks excluded; directories and external integrations are not counted as adoption. |
| Other assets | **Private / unshipped** | R002 replay: reproducible starter candidate, needs license/privacy review. Muse reproducibility checker: internal pending corrections. Skill applicability benchmark: experiment, no uplift yet. Handoff experiment: bounded research, not a release. Ledgerdesk and private holdouts excluded. |

## Traffic preservation

**Dec 16 UTC follow-up:** The [maintainer’s 09:51:01Z read](https://github.com/pedroplmz/venture-os/blob/ops/o001-assignment-ledger/ops/assignments/OSS001-LEDGER.json) reported a Dec 15 daily bucket of **8 views (2 unique)** and **190 clones (23 unique)** in the Dec 2–15 window. Internal QA occurred in that window; the external share is unknown. This is a dated transcription, not an archived response: original API arrays were not supplied, and the staged collector still emits totals only. Do not count this as adoption or use it to backfill daily rows.

[GitHub traffic](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository) retains 14 days. On the **first existing cycle per UTC day** when authorized traffic read access is actually available, save both daily UTC series as `traffic/<owner>-<repo>/<capture-UTC>.json` in this branch. Preserve the source window and UTC capture date, raw daily totals and uniques, and reported window totals. Mark the newest UTC bucket partial. Use the latest valid observation for each repo + metric + day when analyzing; never add overlapping snapshots or sum daily uniques to estimate distinct monthly visitors. An inaccessible endpoint is unknown, not zero; record gaps and do not backfill guesses. Do not add a secret, start billed infrastructure, open a new automation, or use public CI logs for private traffic. Authenticated maintainer exports from the [official read endpoints](https://docs.github.com/en/rest/metrics/traffic) are accepted as manual input. Do not paste credentials into chat or commit them.

## Weekly experiments (no public changes without approval)

| ID / status | Test and bar | Actual result / decision |
|---|---|---|
| W00 · active, pre-release | Reproduce offline wheel and skill onboarding with one independent fresh agent on the exact production revision. Pass: 2/2 entry points (CLI demo and selected host skill discovery), each ≤2 minutes excluding runtime setup, zero secrets, paid dependencies or unsupported prerequisites. Use private copies; count as QA only. | Reference wheel already verified locally; production candidate/host evidence still outstanding. No independent adoption count. |
| W01 · staged, gated | After publication approval, make GitHub README quickstart and authoritative version link the one changed channel. Watch one full week; success = one independently corroborated successful real use; stronger milestone = repeat use. Views/clones secondary. | Not started. If traffic is unreadable or no engagement is observed, label insufficient evidence; do not declare demand failure from zero exposure. |
| Research resource · gated | Once a non-PatchFerry resource clears release gates, one cold reproducibility run using only published-material equivalents. Pass = independent rerun with expected outputs, plus one documented use after approved release. | No release. R002 is next candidate; do not add datasets with hidden answers. |

## Capacity eligibility

- [Claude for Open Source terms](https://www.anthropic.com/claude-for-oss-terms): no qualifying impact route verified. Checked 2026-12-15: `pedroplmz` meets the two-year account-age requirement (account confirmed as existing June 3, 2023 using GitHub-issued account evidence reviewed privately). The [public MIT v0.1.0 release](https://github.com/pedroplmz/patchferry/releases/tag/v0.1.0) is recent public OSS activity, not downstream impact. Count only official categories and exact denominators, not discovery metrics.
- [Codex for Open Source](https://developers.openai.com/community/codex-for-oss): no eligible sustained use or independently verified ecosystem impact established.
- [Qoder Developer Pass](https://docs.qoder.com/events/opensource): checked 2026-12-15. Two-year GitHub age confirmed; the dated MIT release is recent activity evidence. The smaller-tool manual review route is not verified qualification. Supported personal Qoder account, sufficient maintenance evidence and founder approval remain outstanding. For a free account, the month starts at award; align any eventual application with a ready work queue.
- Save new program rows with official URL, checked date, applicant criterion, evidence IDs, unknowns, and whether substantive impact is verified. Any purchase, card requirement, outside communication, submission, or public change stays gated.

Record new evidence by date and exact source. Only a verified measured zero is entered as zero; unobserved or unmeasurable metrics are unverified/unknown. No artificial traffic, downloads, synthetic users, flags to inflate telemetry, bounty swarms, bots, or automated installations.
