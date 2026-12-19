# Dot: technology intelligence, 2026-12-19 19:00 São Paulo (as relayed)

Source: pasted by Pedro into the Venture OS project thread on 2026-12-19T22:06Z. Committed under `ops/DECISION-2026-12-19-focus.md` §3.5. Claims are Dot's and are checked in `ops/INTAKE-2026-12-19-research.md`.

---

Venture technology intelligence · Dec 19, 19:00 São Paulo

Last 24 hours first; Dec 17–18 context where it changes a decision. I've set a daily scan around 19:00 São Paulo. I'll skip quiet days.

**Confirmed developments**

1. Roblox opened early access to Headless Studio MCP. Roblox, Dec 18 (https://devforum.roblox.com/t/early-access-program-headless-roblox-studio-mcp/5038555). Agents can open, edit, playtest and save without a Studio window. That makes parallel game tests practical on supported Windows/macOS machines, but this is gated early access, not Linux CI. Preview behavior can differ from desktop. What it threatens: generic Roblox MCP wrappers and bespoke playtest launchers. Venture move: test whether Last Playable restores the right game state, not whether we can launch Studio. Allow 90 minutes once an authorized Studio runtime and independent scorer are available; don't wait for headless access.

2. Longer runs are becoming native to coding agents. OpenAI's Dec 18 rollout announcement (https://www.youtube.com/watch?v=2Lx_Bgd7ILo) and Astra release notes (https://openai.com/index/introducing-gpt-6-3-astra/) document audio/video understanding and persistent mode for long Codex jobs. API prices are unchanged at $8 input / $0.40 cached input / $40 output per million tokens. Codex CLI 0.179.0, Dec 17 (https://github.com/openai/codex/releases/tag/rust-v0.179.0) also adds Cloud-task pinning. What it enables: long-running implementation with video as debugging context. What it threatens: single-provider resume dashboards. Longer runs still aren't proof of correct work and can consume more time and allowance. Venture move: test Claude Code → Codex recovery against a good manual handoff in one afternoon, using included capacity and an independent acceptance check.

3. Skills are becoming easier to distribute and harder to differentiate. Claude Code 2.1.353, Dec 18 (https://github.com/anthropics/claude-code/releases/tag/v2.1.353) makes MCP-served skills generally available. Copilot CLI's Dec 17 release line (https://github.com/github/copilot-cli/releases/tag/v1.0.128) adds portable hooks, skills and MCP profiles. This enables one integration to deliver tools and instructions, but availability doesn't make client permissions or behavior identical. What it threatens: generic skill installers and prompt packs. Venture move: keep one local skill and smoke-test discovery, invocation and permissions across two clients in half a day; don't build a registry.

**Research and pricing watch.** A Dec 17 preprint (https://arxiv.org/abs/2612.27948) found that a rule stopped one known agent failure but didn't transfer to a held-out task. The study was narrow and didn't establish a gain in correct runs. That weakens the case for prompt-only guardrails: use a hidden variant and a deterministic check before claiming a reliability gain. Mistral's Dec 17 open-weight previews (https://mistral.ai/news/mistral-5/) are worth watching as cost baselines, not a reason to buy GPUs or build a model router. Anthropic's Dec 18 policy (https://www.anthropic.com/news/expanding-safeguards-ai-research) targets LLM pretraining research starting with its next Opus, not ordinary coding today. No portfolio change on either.

**Observed adoption, not a trend yet:** An independent maintainer reran and extended PatchFerry from source (https://github.com/suirindo/agent-role-contracts/issues/134#issuecomment-7857452371), then tested the JSON diagnostic (https://github.com/pedroplmz/patchferry/pull/15#issuecomment-7857712201). One developer tried it; no package install or recurring use is established. The opportunity is useful, reproducible comparisons in projects developers already use.

**Bottom line**

- Top three: Headless Studio, longer native Codex runs, MCP-served skills.
- Opportunity: Prove recovery across agents and after destructive game edits. Contribute useful regression cases, not generic wrappers.
- Threat: Native platforms absorb orchestration and distribution faster than we can differentiate on either.
- One experiment: On the same synthetic obby, compare Last Playable against a named native local save. Blind-score fresh reopen and Play, lost work, and interventions. Time checkpointing separately from recovery. Test Roblox Version History in a separate Roblox-saved fixture, not against a local-only file.
- INVESTIGATE. Run that comparison before new features. If Last Playable doesn't beat native recovery, don't market it as an improvement.
