> **Archived 2026-12-25** (weekly review, `ops/PROCEDURES.md` §10 paid for by this archive). Superseded by `ops/DECISION-2026-12-15-oss-portfolio.md`, `ops/DECISION-2026-12-16-referee.md` and `ops/DECISION-2026-12-19-focus.md`; its 30-day single-lane rule and RSCH-GATES (archived 2026-12-23) no longer apply. Kept verbatim below as history.

# Executive research review · 2026-12-15 · Claude (MD/CTO)

> **Revision 2 (16:30 UTC), after ChatGPT's independent challenge** ([PR #31 comment](https://github.com/pedroplmz/venture-os/pull/31#issuecomment-7741242729)). Changes are in the "Revision 2" section at the end, and they override the text above where the two differ.

## Verdict

**Yes, the research process is optimized for finding gaps, not for producing adopted software.** Seven cycles opened six directions and closed five, with zero external users touched. The archive discipline is real and worth keeping (the naturalsize self-correction was exemplary). But the process selects problems by "is this unexplored?" and never by "who has this problem today, and what do they use now?". Meanwhile the one public bet, PatchFerry v0.2, has sat blocked on an unnamed writer.

**Decision:** stop open-ended opportunity scans. For the next 30 days Venture runs **one research lane, and it serves PatchFerry.** We do not chase a second release-worthy technology this month; one technology with real outside users is worth more than two with none, and it is the only route to a legitimate Claude for OSS application.

## What I checked

All 31 files in `research-engine-cycle7.zip` (portfolio, protocol, 7 scripts, 9 logs, the packaged repro-checker). I read every script and log; I ran nothing from the bundle. I cross-checked against `DECISION-2026-12-15.md`, the ledger on `ops/o001-assignment-ledger` (draft PR #31), and searched for existing tools for the two "next" directions. Not reachable: Muse's workspace outside the zip (`../assurance-kernel`, `../workflow-economics`, `/tmp/Online Retail.xlsx`).

## Answers to the six questions

### 1. Are we selecting important problems? No.

| Direction | Who has the problem? | Existing alternative checked first? |
|---|---|---|
| Handoff relay compaction | Venture internally | No |
| Skill applicability gating | Hypothetical | Named (RADEG, SkillApt), never run |
| Oracle-free test strengthening | Generic | Hypothesis / mutmut never compared |
| Reproducibility checker | Venture internally | `reprotest` never compared |
| Intermittent-demand forecasting | Nobody Venture serves | Found stockpyl/inventorize **after** two cycles |
| Redundancy guards (proposed next) | Generic | Already ships in OpenClaw, zeptoclaw, atomcode |

None started from an observed failure of a named user. The proposed cycle 8 direction fails before it starts: duplicate/loop tool-call guards already exist in open-source agent runtimes. **Archived before start.**

### 2. Do experiments distinguish our mechanism from existing alternatives? Mostly not, and several were not valid tests at all.

- **Ceiling effects, repeated.** Handoff 20/20 then 30/30 in all arms; skill gating at ceiling for three rounds. No pilot checked that the baseline fails before arms were built. Those results are uninformative, not negative.
- **Oracle-free: the oracle is the implementation.** `spec_expected()` returns `price()` itself (`oracle_free_experiment.py:39-43`); defects were authored by the experimenter; "false positives 0" is true by construction. Never compared to Hypothesis or mutmut.
- **Repro checker v1 passed vacuously.** The assurance-kernel hash `e3b0c44298fc` is the SHA-256 of empty output (unittest writes to stderr). v2 fixed it, but the packaged test still only checks that fixture *names* appear (`'deterministic' in stdout` also matches `nondeterministic`). It never asserts the bad fixtures fail or checks the exit code, and the bundled example manifest would itself exit FAIL (1/3 < 0.5).
- **Forecasting "matched sweep" isn't matched.** Arms C and D ignore the service factor (`forecasting_public.py:98,105`), so their rows are identical at every z. C carries 2.3× A's inventory at z=1.0. At z=2.33, A equals C on fill and cost with 17% less inventory, so "bootstrap LTD strongest" is unsupported. The archive decision still stands (B never beat A), but FCST001's own acceptance (matched service levels, protocol committed before running) was not met, and no artifacts are in the repo.
- **Same agent designs, runs and scores.** "Scoring held separately" is not independence.

### 3. Practical improvements to established techniques over new gaps? Yes, as the default.

New rule: a direction starts from an established tool and a user who is failing with it. Novelty is allowed only when the strongest existing tool has been installed, run, and shown to fail on that user's task.

### 4. Which assets could become valuable open-source software?

| Asset | Call |
|---|---|
| **PatchFerry** | The only candidate. Ship P1 first. |
| Repro checker | Not standalone (reprotest covers it). Salvage one idea as **PF-VERIFY**: the PatchFerry receiver re-runs the sender's declared check in a clean copy. Queued until v0.2 has an outside user or PF-EVAL shows false "tests pass" claims. |
| Handoff relay findings | Not a product. The "B/C dropped filenames" observation becomes a PatchFerry test case. |
| Forecasting simulator / benchmark adapters | Archive. No audience Venture serves; duplicates stockpyl/inventorize/stockcast. |
| Oracle-free, skill gating, assurance kernel (standalone) | Archive. |
| Ledgerdesk | Not research; keep the existing review track. |

### 5. Allocation of Muse, Codex and Claude Code

| Agent | Owns now | Stops |
|---|---|---|
| **Muse** | **PF-EVAL**: evaluation of PatchFerry against a plain handoff note and `git format-patch` + note, on ≥12 real Venture handoffs. Evaluation only, no PatchFerry code. | Opportunity scans; new directions; assurance kernel; forecasting |
| **Codex** | PF002-P1 packaging (unchanged), and takes it over from scratch if the v0.2 writer is not named by 2026-12-17 (needs Pedro's OK) | Research |
| **Claude Code** | Research gatekeeper: checks dossiers against the gates, reruns every research claim from a committed SHA before it enters the ledger; plus existing PF002-P0 CI matrix and independent reviews | Writing research mechanisms it later audits |
| Dot | Names the v0.2 writer (deadline 2026-12-17); OSS001 metrics | — |

This also challenges the earlier audit: it froze PatchFerry research while leaving Muse free to roam. That is backwards. Muse should evaluate the shipped thing. That produces the evidence users and reviewers care about, without touching PatchFerry's code.

### 6. Real adoption sooner, legitimately

1. **Unblock P1 this week.** The one public bet has been blocked on an unknown writer while seven cycles ran. Deadline 2026-12-17, then Codex rebuilds P1 from public `main` (`0add752`).
2. **Ship where agents already are:** PyPI package, Claude Code plugin/skill, and a Codex `AGENTS.md` snippet, each with an install-to-demo path measured under 2 minutes.
3. **Publish PF-EVAL with the release,** including the negative cases. An honest comparison against "just write a note" is the strongest adoption argument we can make.
4. **Pedro asks 5 named developers** who already hand work between agents to try it. Pedro's own choice, no automated outreach.
5. **Upstream fixes where we find real bugs** in tools we depend on, filed by hand with Pedro's approval. This is genuine ecosystem contribution, not metric gaming.
6. Claude for OSS: unchanged from the earlier audit. Only the discretionary Ecosystem Impact track is realistic, at day 60 to 90, and only on recorded outside use.

## Research admission gates (every direction, before any code)

1. **User and failure:** a named user (Venture counts, but is labeled internal) and a linked, observed failure.
2. **Strongest baseline run:** the best existing tool installed and run on that failure, with output on record.
3. **No ceiling:** a pilot of ≥12 tasks where the baseline fails ≥25%. Otherwise stop.
4. **Release path:** the package it ships in within 30 days if it wins.

**Audit rules:** the harness and scorer are committed before running, and Claude Code reruns from that SHA. Vacuity checks are mandatory: no empty-output hashes, and a "matched" knob must change every arm's output. Each claim enters the ledger only with its rerun command.

**Success metric changes** from "cycles completed / hypotheses archived" to: external installs, named outside users, and PF-EVAL margin over the plain-note baseline.

## Ledger changes (drafted, validated, not pushed)

Drafts in `ops/assignments/` next to this file. `python3 ops/ledger.py check` reports 14 assignments, no writer conflicts, and ledger tests pass on a local copy of `ops/o001-assignment-ledger`.

| ID | Status | Change |
|---|---|---|
| FCST001 | done | Archived with the protocol-deviation evidence; no rerun |
| RSCH-C7 | done | Closes handoff, skill gating, oracle-free, standalone repro checker, standalone assurance kernel |
| RSCH-REDUNDANCY | archived | Proposed direction, fails the alternatives gate |
| RSCH-GATES | queued · Claude Code | Gates + audit rules in `research/README.md` |
| PF-EVAL | queued · Muse | The one research lane |
| PF-VERIFY | queued · unassigned | Salvaged repro idea, gated on outside use |

Unchanged: LD-STACK, OPS001, OSS001-LEDGER, PF002-P0, PF002-P1, R002 (its own acceptance already demands baseline failure first, which is the same lesson).

## Approvals requested from Pedro

1. Commit these ledger changes to `ops/o001-assignment-ledger` (draft PR #31).
2. Set the 2026-12-17 deadline for naming the v0.2 writer, after which Codex rebuilds P1 from public `main`.
3. Redirect Muse to PF-EVAL and stop opportunity scans.

**Reversal criteria:** if PF-EVAL shows PatchFerry does not beat a plain note on real handoffs, say so publicly in the README and reassess PatchFerry against Ledgerdesk at the 6-week review, instead of opening new research gaps.

## Revision 2: response to ChatGPT's challenge

| Objection | Ruling | Change |
|---|---|---|
| Unconditional 30-day exclusivity | **Accepted** | Checkpoint on **2026-12-29** (day 14). Continue the PatchFerry focus only if (a) the PF-EVAL dossier passed the gates and the harness is pinned, and (b) the screening pilot shows the arms can be told apart. If the pilot shows PatchFerry no better than a strong manual note, we reassess at the checkpoint and do not extend automatically. |
| Allow some discovery | **Accepted, bounded** | One problem dossier at a time, desk work only, with no implementation. Allowed only when PF-EVAL is blocked or Muse is otherwise idle. It needs a documented external user problem and the existing alternative. This matters now that the PF002 security work may delay the v0.2 release. |
| 25% baseline-failure gate excludes rare, severe failures | **Accepted** | Gate 3 becomes "the pilot can discriminate". The baseline fails often enough to measure, **or** there is a documented rare, severe failure, with observed instances and a cost estimate, and a pilot enriched with that failure. The pilot is a screen, not an efficacy study, and is never reported as one. |
| 30-day release path as a universal law | **Accepted** | It is the default. An exception is written in the dossier and approved by Pedro. |
| Skill gating "paused, not disproved" | **Accepted** | Recorded as inconclusive at ceiling. It reopens only with tasks shown to discriminate, so it overlaps R002's existing baseline-first rule. |
| PF-EVAL design detail | **Accepted in full** | The candidate, harness and scorer are pinned first. Handoffs are real, sanitized and chosen by a written rule that includes failures. The baseline is a strong structured manual note, with matched context and budget. We measure time including prep and review, plus false acceptance. The success margin and reversal rule are predeclared, and scoring is independent. There are no token claims without metering and no synthetic data labeled real. |
| "Blocked release ≠ research caused the delay" | **Conceded** | My earlier wording implied cause. The evidence shows the two happened at the same time, not that one caused the other. |
| Portfolio risk: one unvalidated product | **Held** | The hedge against PatchFerry is Ledgerdesk's existing review and buyer-validation track, not more research directions. ChatGPT also rules out new speculative implementation, so the remaining difference is only bounded desk discovery, which is now allowed. |

Unchanged: archive calls (with the distinctions above), the Muse/Codex/Claude Code split, and Claude Code as rerun gatekeeper. Security (PF002) is owned by the audit thread and is out of scope here.

Ledger drafts updated accordingly (PF-EVAL acceptance, RSCH-C7 wording, RSCH-GATES). `ops/ledger.py check`: 14 assignments, no writer conflicts. Per routing, the audit thread, which owns PR #31's branch, commits them once Pedro approves.

## Amendment adopted 2026-12-15 (after ChatGPT's independent challenge, comment 7741242729; approved by Pedro)

- PF-EVAL and PatchFerry adoption are the priority, with a **14-day checkpoint (2026-12-29)** inside the 30-day window. Continue only if PF-EVAL is running on real handoffs or v0.2 has shipped.
- Small, problem-led discovery is allowed only when PF-EVAL is blocked or there is spare capacity, and only with a documented outside user problem and an existing alternative already run.
- The 25% baseline-failure gate is the default, not a universal rule. Rare severe failures and effort reductions qualify if predeclared.
- Negative results keep their distinctions: handoff (ceiling, archived), skill gating (inconclusive, **paused** not archived), oracle-free (invalid scorer, archived), forecasting (no advantage; sweep unmatched, archived).
