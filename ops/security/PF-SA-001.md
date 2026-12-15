# PF-SA-001 · Repository-local signing configuration can make `relay.py validate` run a configured program

Severity: low · CWE-15 · affected <= 0.1.0 · fixed 0.1.1

Status: private. GitHub advisory API is blocked from the agent proxy and the agent browser is not signed in to GitHub, so the GHSA draft is not filed. Disclosure path decided below.

### Impact
In PatchFerry v0.1.0, `relay.py validate` inspects commit history with `git log`. If the checkout's own `.git/config` sets `log.showSignature=true` and a `gpg.program` (or another signing program), and the checked-out history contains a signed commit, Git runs that program during validation. Someone who can write the checkout's `.git/config` can therefore cause a program of their choosing to run when the checkpoint is validated.

A normal `git clone` does not copy `.git/config`, so the realistic exposure is validating a checkout, worktree or archive whose `.git` directory was prepared by someone else. PatchFerry's documented model is a trusted local checkout; this issue falls outside what that model should allow, so it is fixed.

### Patches
Fixed in v0.1.1: every Git call made by PatchFerry sets `log.showSignature=false`, and a regression test proves a repository-configured signing program never runs.

### Workarounds
Before v0.1.1, only validate checkouts whose `.git/config` you control, or check `git config --local --get log.showSignature` first.

### Credit
Found during Venture's internal PF002 hardening review and independently confirmed on Linux (Git 2.43.0, Python 3.12.3) and Windows (Git 2.56.1, Python 3.14.4).
