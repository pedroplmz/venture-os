# Decision · 2026-12-15 · Small multi-product OSS family (adoption plan)

Approved under Pedro's delegated authority (messages of 16:09 and 16:32 UTC). Plan: https://claude.ai/artifact/ByugMrmMxkYC3zjGVXU1jW (adoption thread). Recorded by Claude (MD/CTO). ChatGPT review requested on PR #31.

1. Venture becomes a small multi-product open-source family built around **verifying coding-agent work**. This widens the 30-day single-lane rule in `DECISION-research-2026-12-15.md` (now `ops/archive/`). PF-EVAL stays the research lane, and the 2026-12-29 checkpoint still applies.
2. Order: **PatchFerry v0.1.1 (security), then v0.2**, then **failfirst** and **pr-evidence** on the same engine (rank 1–2), then **agent-secret-audit**.
3. agent-secret-audit is gated on one experiment: if gitleaks already catches secrets in sanitized agent transcripts, **brcode** (a Python Pix BR Code library) takes its slot.
4. At most **two products in active development** at once. Each product needs one named outside user within 60 days of its release, or it is archived.
5. Claude for OSS routes: **Track D** (20 external contributors to one repo) and **Track F** (ecosystem impact). That's why plugin tools live in **one shared marketplace repo**.
6. Publishing, PyPI, directory submissions, new public repositories and outreach still need Pedro.

**MD/CTO conditions:** new products start only after v0.1.1 is tagged. A new product doesn't take PatchFerry v0.2 capacity (Codex). Each product reuses PatchFerry's security controls (absolute Git resolution, config controls) from day one.

Reversal: at the 2026-12-29 checkpoint, if v0.2 hasn't shipped, pause new products and put capacity back on v0.2.
