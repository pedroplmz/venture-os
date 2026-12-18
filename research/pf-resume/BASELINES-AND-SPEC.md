# PF-RESUME · baselines and first spec · 2026-12-18

Assignment PF-RESUME (Claude Code). North Star: M1 adoption, M3 trust. This is the day 1–7 comparison from `ops/STRATEGY-2026-12-17-joint.md` §7. It is desk research only: no external code was installed or run.

## Finding

**Moving context between coding agents is solved many times over. Checking that context before you trust it is not.** We found eight tools that hand a session from Claude Code to Codex (and others). None of the pages we read says the receiving agent re-checks the repository state or re-runs the claimed tests before it continues. The closest, agentswap, lists "make `git diff` a verified fact" as a future feature.

So PF-RESUME should not compete on transfer. It should be the **verification step that runs after any transfer tool**, including none at all.

## Baselines (read 2026-12-18; vendor claims, not reproduced)

| Tool | What moves | Receiver checks state? | Source |
|---|---|---|---|
| agentswap (PyPI 0.1.0, 2026-08-07, MIT) | ~1,000-token brief from the session file; Claude Code gets a resumable session | Receiver restates the state and waits for confirmation. `git diff` as a verified fact is "future" | [pypi.org/project/agentswap](https://pypi.org/project/agentswap/) |
| baton (Rust CLI + MCP; 26 stars) | Full transcript through a canonical format, written natively for 6 agents | Not described | [github.com/kaseban/baton](https://github.com/kaseban/baton) |
| handoff (TStansel, Rust) | Markdown file from session files, plus branch, commit, changed files and an optional diff | Not described; the prompt asks the agent to inspect files | [github.com/TStansel/handoff](https://github.com/TStansel/handoff) |
| continues (npm) and casr (Rust) | Prose handoff, or native session conversion | Not described; dry-run previews only | [article, 2026-06-01](https://codex.danielvaughan.com/2026/06/01/codex-cli-cross-agent-session-portability-continues-casr-handoff/) |
| LegCLI (Python, 2026-09-19) | Switches from Claude Code to Codex when the cap nears; keeps history | Not described; "90% accuracy" is self-reported | [emergent.sh](https://emergent.sh/news/legcli-switches-claude-code-codex-when-limits) |
| Speakeasy session portability (commercial, 2026-08-26) | Handoff prompt with task, recent turns and files touched; audit event | Not described | [speakeasy.com](https://www.speakeasy.com/blog/release-agent-session-portability) |
| Entire Checkpoints (open source, $60M seed) | Links commits to the prompts and transcripts that produced them | Provenance, not re-checking | [TechCrunch](https://techcrunch.com/2026/02/10/former-github-ceo-raises-record-60m-dev-tool-seed-round-at-300m-valuation/) |
| A good manual note | Commit, criteria, next step | No; PatchFerry's own benchmark ties it 10/10 on completeness | `patchferry/BENCHMARKS.md` |

**Limit of this table:** "not described" means the public page doesn't say so. It doesn't prove the feature is absent. Before any public "only we do X" claim, an agent other than the builder installs the top three and checks.

## What PF-RESUME adds

`patchferry resume` (and a `/patchferry-resume` skill for Claude Code and Codex) produces a **resume report** before the receiving agent writes anything:

| Check | Result per item | Already in PatchFerry? |
|---|---|---|
| Branch and HEAD match what the sender claimed | verified / contradicted | Yes (`validate`) |
| Work is committed and the tree is clean, or the dirty files are listed | verified / contradicted | Yes |
| Every claimed "passing" check is re-run in this checkout | verified / contradicted / not runnable | **New** |
| Every claimed "failing" check still fails (so the receiver starts from the real failure) | verified / contradicted | **New** (the demo does it by hand) |
| Pending criteria and the next step | carried over as claims, marked unverified | Yes |

The report ends with one line the agent and the human can both act on, for example `3 of 4 claims verified; "tests pass" contradicted: test_auth fails at a1b2c3d`.

**Input:** a PatchFerry checkpoint, or a brief from another tool plus the repository. Adapters for agentswap and handoff briefs come later and only on request.

## Trust boundary (needs a security review before code)

PatchFerry promises today that it "never runs your tests or checkpoint text" (README). Re-running checks changes that promise, so:

1. **Commands come only from the repository, at the base commit.** They are read from a committed file (for example `.patchferry/checks.toml`), never from the sender's checkpoint or brief. A sender can name a criterion ID but can't supply its command.
2. **Opt-in per repository**, and the receiving human confirms the command list the first time.
3. Run with a minimal environment and a timeout. Output is captured and its digest recorded. The checkpoint's text is never run.
4. SECURITY.md gains a "check execution" section. `validate` stays read-only as it is today.

## Acceptance (from the joint strategy's 8 product properties)

- Install and first report in under 2 minutes on a fresh machine with Claude Code, then Codex.
- The demo shows a resume where the sender's "tests pass" claim is false and the report catches it.
- Comparison harness: the same 12+ interrupted tasks, with **some sender claims made false on purpose**. Arms:
    - PatchFerry resume;
    - agentswap brief;
    - strong manual note.

  Measure false claims accepted, time to first correct edit and tokens where metered. The harness and scorer are committed before running; another agent runs it; negative results are published.
- Works with Python 3.12+ and Git 2.43+ (current floor), with no runtime dependencies.

## Open questions for Pedro

1. Is it OK to change the "never runs your tests" promise to "runs only the repository's own declared checks, opt-in"? This is the core of the product.
2. Should the GAME001 last-playable skill share this report format later (verified "playable" claims)? The idea fits, but it's not in scope now.
