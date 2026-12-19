# venture-os public-visibility readiness scan, 2026-12-17

Requested by Pedro on 2026-12-17 ("sure" to preparing venture-os to go public, Pedro flipping the switch). Scanner: Claude (MD/CTO daily-cycle thread). Not yet re-checked by a second agent, so per the operating law this is **reported, not verified** until another agent reruns it.

## Scope

- Full mirror clone of every ref, including `refs/pull/*` (PR heads stay public even if branches are deleted): 126 commits, every reachable blob. main was `880a353df11ec2f70e0f16c762bc9134a20d8519` at scan time.
- All 37 issues/PRs and 66 issue/PR comments (titles and bodies) via the GitHub API.
- Method: a standard-library regex scan written for this check (AWS, GitHub, Anthropic, OpenAI, Slack, Google, Stripe keys; private-key blocks; JWTs; `password/secret/token = …` assignments; credentials in URLs; emails; Brazilian CPF and phone numbers; home-directory paths), plus a keyword sweep (employer, salary, bank, iCloud/Apple ID, full name) and manual review of binaries. Third-party scanners (gitleaks, detect-secrets) were not installed: unreviewed binaries are outside the agent rules.

## Findings

| # | Finding | Severity | Action |
|---|---|---|---|
| 1 | No API keys, tokens, private keys, passwords or credentials in any blob, issue or comment | — | none |
| 2 | 15 commits authored as `Pedro Lucas Machado <…@privaterelay.appleid.com>` (Apple "Hide My Email" relay). Pedro's full name and that relay address become public. The commits are also in `refs/pull/1/head` and `refs/pull/4/head`, which only GitHub Support can purge, so a history rewrite cannot fully remove them | low (privacy, spam) | Pedro decides: accept, or deactivate that relay in Apple ID settings after going public. Future commits should use `135419411+pedroplmz@users.noreply.github.com` |
| 3 | All other emails are synthetic `@example.invalid` fixtures, `noreply@anthropic.com` or GitHub noreply | — | none |
| 4 | `employer` appears only inside rules that forbid using employer data; `WhatsApp` only in public merchant return-policy citations (issue 8) | — | none |
| 5 | Committed `.pyc` files in history embed the container path `/home/user/venture-os` (not personal). Not on main | — | `.gitignore` added for `__pycache__/`, `*.pyc`, `.env*`, keys, `verify.json` |
| 6 | `project-secret-starter.zip` (2026-12-08) holds the same AGENTS.md/secret/ docs that are in the tree; no secrets | — | none |
| 7 | Prototype screenshots (`prototypes/p003/evidence/*.png`) show synthetic invoices only (checked 2 of 7 by eye) | — | none |
| 8 | Business-sensitive but not secret: Project SECRET discovery notes, commercial models and pricing hypotheses, portfolio candidates, agent coordination history on issues and PR 31 | business choice | Becomes public. Pedro accepted running in public |
| 9 | Security workflow: embargoed fixes were developed on private venture-os branches (`pf-private/v0.1.1-rc`). That pattern leaks once the repo is public. PF-SA-001/002 are already released in v0.1.1, so nothing embargoed is exposed today | process | Rules changed: embargoed fixes go to a GitHub private security advisory fork |
| 10 | CI: one workflow (`verify.yml`), `pull_request` trigger, no `pull_request_target`, no `secrets.*`, no self-hosted runners. Actions logs and artifacts become public | — | Pedro: set "Require approval for all outside collaborators" for fork PR workflows |

## Rule changes in this PR

- `AGENTS.md`: "Confirm repository private before writing" becomes "treat everything as public" with the embargo rule.
- `CLAUDE.md` start-of-session step 1: check `.visibility`, write as if public.
- `README.md`: no longer describes the studio as private.

## Addendum 2026-12-19: rescan after going public

venture-os went public on 2026-12-19. I re-ran the same scanner on a fresh mirror of every ref: 169 commits, 236 objects new since the first scan, main `5db389f0a2ca4ffb92b70690d2473bf556bb1a97`. I also re-ran it over the 37 issues and PRs updated since 2026-12-17, with their comments. No keys, tokens, credentials, personal emails or phone numbers were found, and no new binary files were added. Every commit since 2026-12-17 uses `noreply@anthropic.com` or Pedro's GitHub noreply address. The only matches are this report's own mentions of those addresses and of `/home/user`. Same caveat as before: this is reported, not verified, until a second agent reruns it.

Records that still called the repo private were reconciled: `ops/OPERATING-LAW.md`, `ops/STRATEGY-2026-12-17-joint.md`, `ops/security/PF-SA-001.md`, and PF002-P1 and OSS-MARKETPLACE in `ops/assignments/`. `secret/STATE.md`, `secret/BACKLOG.md` and `secret/DECISIONS.md` are changed in a separate PR, because they sit outside `ops/`.
