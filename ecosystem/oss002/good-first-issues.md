# PatchFerry good-first-issue drafts (file after v0.1.1 is tagged)

Owner: OSS002-ADOPT. Each is a real, bounded task a newcomer can finish in an afternoon without touching queue or Git-safety logic. File them in pedroplmz/patchferry with labels `good first issue` and `help wanted`. Do not mention unreleased security work. Re-check each against the tagged revision before filing.

## 1. Name the missing or unexpected keys in checkpoint errors
`validate` reports `invalid checkpoint fields or version` for any key mismatch. Report which keys are missing or unexpected, e.g. `missing: next; unexpected: notes`. Acceptance: a unit test per case in `test_relay.py`; message still printed on stderr with exit code 2; no change to what is accepted.

## 2. Publish a JSON Schema for the checkpoint
Add `checkpoint.schema.json` (draft 2020-12) describing the fields `validate` accepts, so editors and agents can autocomplete it. Acceptance: `sample-checkpoint.json` validates against it (test may skip when `jsonschema` is not installed, since PatchFerry stays dependency-free); docs link to it; Git-dependent rules (exact commit, scope) are noted as not expressible in the schema.

## 3. Document the JSON output of every command
Add `docs/output.md` with the keys each command prints (`init`, `interrupt`, `claim`, `resume`, `save`, `finish`, `inspect`, `validate`) and an example of each, taken from a real run. Acceptance: examples produced by running the commands, not hand-written.

## 4. Shell and PowerShell hand-off scripts
Add `examples/shell/handoff.sh` and `examples/powershell/handoff.ps1` that run the README flow end to end in a temporary directory, like `demo.py` but using only the CLI. Acceptance: both exit 0 on a clean machine with Python 3.12+ and Git 2.43+; README in each folder.

## 5. Run the LangGraph example on Windows and macOS
`examples/langgraph/handoff_graph.py` is verified on Linux only. Run it on Windows and macOS, fix any path or line-ending issue, and report Python, Git and LangGraph versions in the PR. Acceptance: example exits 0 on both; any fix keeps the Linux run passing.

## Not good-first-issues: larger items from adoption research (2026-12-15)
- Per-criterion evidence status (verified / believed / unverified) and re-checking `completed` claims on pickup. Changes the checkpoint schema and `relay.py`; belongs to the v0.2 writer (PF002-P1), not a newcomer.
- `SKILL.md` in Agent Skills format and a plugin in a Venture-owned marketplace repo: PF002-P1 scope (`skills/`). Publishing and directory submission need Pedro.
- CONTRIBUTING: state that PRs are reviewed by a human maintainer and that unsolicited bulk agent-written PRs are closed. Do with the CONTRIBUTING update after v0.1.1.
