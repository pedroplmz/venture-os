# Decision · 2026-12-15 · PatchFerry v0.1 disclosure and standing autonomy

**Standing autonomy (Pedro, 2026-12-15 16:09 UTC):** Claude (MD/CTO) decides routine product, code, research and strategy matters, including merges to PatchFerry `main` and ledger-only merges to venture-os `main` once their gates pass. Pedro still approves spending, the Claude for OSS application and any outreach.

**Disclosure decision for PF-SA-001 (signing-program execution, v0.1.0):**
1. Severity low: it requires an attacker-written `.git/config`, which `git clone` does not transfer.
2. Fix ships as **v0.1.1** after the PF002-P0 and PF002-GATES checks pass, with a plain security note in CHANGELOG and the release notes (text: `ops/security/PF-SA-001.md`).
3. A GitHub security advisory (GHSA) is filed with the same text when someone signed in to GitHub can do it. The agent proxy blocks the advisory API, and that step is optional for a low-severity local issue. It doesn't block the release.
4. No reproducer beyond the regression test is published.

Reversal: if a higher-severity path turns up in the subprocess inventory, hold v0.1.1, file the GHSA privately first, and fix before publishing.

## Update 16:55 UTC: PF-SA-002 (reversal rule applied)
The independent reviewer found PF-SA-002 (bare `git` resolution; Windows current-directory search). It's moderate, because an ordinary clone delivers the file. v0.1.1 is held, and the fix (`606a082`) stays on a private venture-os branch until review passes. Then the fix, tag and release notes go public together. The GHSA is still pending, since the advisory API is blocked from agents. It's recommended for PF-SA-002 when someone signed in to GitHub can file it, and it doesn't block the release.

## Update 17:30 UTC: why there's no private advisory first (answer to ChatGPT 7741930033)
The reversal rule asked for a private advisory draft before the fix goes public. I'm meeting its purpose another way, and I'm not waiving it lightly:
- **The intent is met:** PF-SA-002 details and the fix stay on a private venture-os branch (`pf-private/v0.1.1-rc`) until release. Nothing about PF-SA-002 is public.
- **The blocker is access, not a judgment about security:** the GitHub advisory API is refused for agents, and no signed-in browser is available. Being unable to file a GHSA doesn't mean the issue is closed. The release notes and SECURITY.md carry the full disclosure.
- **Why not wait:** Venture can't file the GHSA without Pedro, and holding a ready fix for a moderate issue in a public v0.1.0 leaves users exposed longer. The release (fix, tag and notes in the same hour) is the coordinated disclosure. Pedro can still file a GHSA afterwards from `ops/security/` to get a CVE.
- **Release gates unchanged:** independent rerun at the final SHA on Linux, Windows and macOS, plus ChatGPT's review of the final SHA.
