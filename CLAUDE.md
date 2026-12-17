# Claude Code in Venture OS

Canonical rules live elsewhere; this file only loads them and adds Claude-specific procedure. If anything here conflicts with them, they win.

@AGENTS.md
@secret/STATE.md
@secret/BACKLOG.md

Read on demand, not every session: `secret/THESIS.md`, `secret/WORKFLOW.md`, the active `secret/missions/` file, `secret/DECISIONS.md`, and the README's Dot → Codex handoff contract.

## Start of session

1. Check visibility with `gh api repos/pedroplmz/venture-os --jq .visibility` and write as if it is public: Pedro decided on 2026-12-17 to prepare venture-os to run in public. No secrets, personal data, employer material or unreleased security details in commits, issues or PR comments; embargoed fixes go to a private security advisory fork.
2. List open PRs and recently pushed branches before choosing work. Each open PR branch has one writer (usually Codex or Dot); do not commit to it. Review it read-only with `git worktree add --detach <scratch-dir> origin/<branch>`.
3. Treat reports of progress as claims until reproduced at an exact revision.
4. Read `ops/NORTH-STAR.md` on the ledger branch and rank work by the metric it moves soonest.

## Checkpoint (before every push or handoff)

```sh
python3 tools/verify.py > verify.json   # exit 0 required; commit first so dirty=false
```

CI runs the same gate on every pull request (`.github/workflows/verify.yml`).

Report, in this order: branch, exact revision, `verify.json` status and per-suite counts, files changed, commands run, limitations, blockers, approval needed, next action. Mark anything not reproduced as reported, not verified. Internal runs, clones and installs are QA, never adoption.

## Limits

No pushes to `main` or another writer's branch. Merge only what `ops/DECISION-2026-12-15-security-and-autonomy.md` delegates or Pedro approves explicitly. No publication, outreach, spending, new paid services or Claude for OSS application without Pedro. Routine reversible engineering on `claude/*` branches proceeds without waiting.
