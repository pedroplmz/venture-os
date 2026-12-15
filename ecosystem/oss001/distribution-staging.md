# OSS001 distribution staging and provider fallback · Dec 15

Nothing here is authorized for submission, release, publication or outreach. This is a private staging area.

## Release-ready copy after scope approval

**Title:** PatchFerry — local Git checkpoints for interrupted coding-agent work

**Description:** Resume work at the intended Git revision with the required checks and a current owner. PatchFerry runs locally as a Python CLI or library. The demo uses a disposable repository. It does not replace CI or authenticate agents.

**10-minute track:** Verify wheel checksum → create Python 3.12+ environment with supported Git → install from a reviewed wheel using `python -m pip install --no-index --no-deps /path/to/reviewed.whl` → run `patchferry demo` → confirm exact recovery and two terminal fixture tests. Install the reviewed `skills/patchferry` directory separately into `.agents/skills/patchferry` (Codex) or `.claude/skills/patchferry` (Claude Code). Verify real host discovery before claiming compatibility. Current production revision `fc70dabe5acd5d5afd538f7ab661c3b9648afba1` has **Codex-reported** native skill discovery, Git 2.43 Linux, Worktrunk and experimental LangGraph results. Claude Code, Windows/macOS and independent artifact intake remain pending. Private release handoff reportedly created in the Codex task; still inaccessible in shared Library.

| Channel | Submission packet / decision |
|---|---|
| GitHub release and [Topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) | Ship approved reproducible release metadata, short demo, digest and known limits; stage topics `git`, `python`, `developer-tools`, `agent-skills`, `coding-agents`, `checkpointing`. Best first channel; no approval inferred. |
| PyPI / [TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/) | Stage name confirmation, summary above, supported Python/Git, MIT for exact cleared artifact, project/docs URLs, clean wheel/sdist, `twine check`, checksums and a reproducible public install journey. TestPyPI also requires separate approval and a suitable verified publishing account; no uploads. |
| Agent Skills manual install / [skills.sh](https://www.skills.sh/docs/faq) | Stage Codex and Claude paths, use-case description and CLI dependency. Verify native discover/run on exact candidate. Optional directory lookup only after public vetted source and approval; no artificial installs or metric campaigns. |
| GitHub Marketplace [Actions](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/publish-in-github-marketplace) / [Apps](https://docs.github.com/en/apps/github-marketplace/creating-apps-for-github-marketplace/requirements-for-listing-an-app) | Current wheel/skill qualifies for neither listing type. Do not build an Action/App solely for discoverability. Revisit only when validated CI demand warrants the actual integration and official prerequisites are met. |
| Research asset or technical launch note | Reusable template: plain problem → command to reproduce → measured winner and counterexample → exact artifact/manifest/license → how to report independent use. R002 replay is a candidate after license/privacy; Muse v3 is an internal tool, not ready to list. Avoid third-party posts as default; no submission or outreach without scoped approval. |

## Weekly test, not engagement theatre

Stage docs and measure private fresh install friction now. After scoped approval, change only the public README/topic packaging, start a new seven-day window, and collect one independently corroborated workflow use; durable signal is repeat use. Track registry downloads, directory installs, GitHub views/clones, external dependent repos/packages, substantive contributors and real use separately. No reliable signal is a recorded unknown, not fake zeros.

### Capture authorized traffic exports

If a maintainer has an approved read session, collect the two official daily REST payloads without exposing credentials:

```
gh api --method GET 'repos/pedroplmz/patchferry/traffic/views?per=day' > views.json
gh api --method GET 'repos/pedroplmz/patchferry/traffic/clones?per=day' > clones.json
python ecosystem/oss001/traffic_snapshot.py pedroplmz/patchferry views.json clones.json snapshot.json
```

Pass `--captured-at` when importing a prior export. Save only reviewed metrics in the private ledger. The importer never calls GitHub, validates separate daily UTC series, marks the newest day partial and refuses overwrites. GitHub limits the available window to 14 days. An empty authenticated valid result is different from a login/permission error. The current cloud GitHub CLI is unauthenticated and browser shows sign-in; first real capture remains blocked.

## Temporary provider outage rule

1. At confirmed quota/error, mark unavailable with the observed evidence; no repeated attempts, quota bypass, paid fallback or shadow writer.
2. Preserve task ID or asset SHA, last result, next smallest runnable step, real blockers, and audience. Read the existing ledger first.
3. Reassign essentials to an authorized owner and keep one writer per workstream. In this outage: Dot owns distribution copy, evidence checks and resource intake; native agents can verify bounded public facts; Muse retains assigned research; Codex retains production. Defer generic commercial scans and new channels with no evidence.
4. Verify artifacts and report separately as reported, reproduced, blocked or queued. When provider capacity returns, transfer only live checkpoint material and close overlapping work rather than restarting or duplicating it.
