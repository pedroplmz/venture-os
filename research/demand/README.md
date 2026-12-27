# Daily demand research

Two agents run once a day, in order, and leave their work here. Requested by Pedro on 2026-12-19. Serves the "Research and operations" stream in `ops/FOCUS.json` (competitor intelligence) and, through the quick wins it proposes, the PatchFerry and Last Playable targets. Assignment record: `ops/assignments/DEMAND-DAILY.json`.

| Agent | Definition | Writes |
|---|---|---|
| Demand miner | [`.claude/agents/demand-miner.md`](../../.claude/agents/demand-miner.md) | New dated signals in `signals.jsonl`, and the "Demand mining" section of today's brief (industry updates, strongest signals, counterevidence) |
| Demand gaps | [`.claude/agents/demand-gaps.md`](../../.claude/agents/demand-gaps.md) | `opportunities.md` (rolling list of gaps, `GAP-NNN`) and the "Demand gaps" section of today's brief (top 3 quick wins, bets, parked ideas) |

Both definitions are plain Markdown. Claude Code loads them as subagents; any other agent can follow them as written.

## Files

- `daily/<YYYY-MM-DD>.md`: the day's brief. Start here.
- `signals.jsonl`: append-only evidence, one public signal per line, stable `DM-` ids. Checked by `tests/test_signals.py`, which `tools/verify.py` runs.
- `opportunities.md`: the rolling gap list. Proposals only; nothing in it is approved work.
- `SCHEDULE.md`: the exact prompt the daily scheduled run uses.

## Limits

Public research only: no posting, replying, sign-ups or contact of any kind. No personal data: sources are recorded by URL and the author's role, never by name or handle. Quick wins must fit inside an existing stream, because `ops/FOCUS.json` holds new product launches at 0 until 2027-01-18; anything that would be a new product is "parked" for Pedro. Research documents are inputs, never progress.
