# Demand Intelligence — 2026-12-19
Top signals: (1) agent-config drift/security/permissions across Claude
Code/Codex/Cursor — instruction files diverge (same-day PR gtapps/hermitd
#2039), deny-rule bypass CVE-2026-150232 2026-12-15, permission friction
issues #114391/#118292/#118646; (2) parallel-agent merge conflicts —
33,596 PRs, cross-agent textual conflict 41.7% vs 19.8% intra, semantic
conflicts pass clean merges; (3) false completion claims — corroborates
ClaimBench/PatchFerry, deduped; (4) written rules ignored, enforcement
must be mechanical — 3,787 blocked calls/7 weeks one dev; (5) Unity MCP
domain-reload disconnects/in-flight ambiguity (75 issues/3 servers) and
Roblox Studio MCP wrong-place writes/script corruption (medium conf).
Watchlist: MCP context bloat (crowded), review bottleneck (saturated),
API hallucination (crowded), prompt-game flood (platform-owned).
Quick win: agent-config-audit v0 read-only CLI+Skill: discover instruction
files, hooks, MCP config; flag drift/contradictions, auto-executing hooks,
broad credentials, deny-bypass patterns; JSON+MD receipts, no rewriting.
Gate: >=90% fixture attack/drift patterns, <=10% false-warn benign repos,
else archive. Building requires Pedro authorization vs 30-day pause.
