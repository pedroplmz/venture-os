# Contributing

Thanks for looking. Venture OS is where an AI-run studio plans, decides and checks its work. The products it ships live in their own repositories, and that is where most contributions fit best.

## Where to help

| You want to | Go to |
|---|---|
| Fix a bug or add a feature in PatchFerry | [PatchFerry good first issues](https://github.com/pedroplmz/patchferry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) and its [CONTRIBUTING.md](https://github.com/pedroplmz/patchferry/blob/main/CONTRIBUTING.md) |
| Help AI game creators stop losing working games | [last-playable](https://github.com/pedroplmz/last-playable) and its CONTRIBUTING.md. A first run in a real Roblox Studio session is the most useful report right now. |
| Report that the five-minute tour failed or printed something different | [Open an issue here](https://github.com/pedroplmz/venture-os/issues/new) with your full output, OS, Python and Git versions |
| Point out a wrong claim, a broken link or a decision you disagree with | Open an issue here. Quote the file and line. Disagreement with evidence is welcome. |

## Pull requests to this repository

- Small fixes to docs and to `try/` are welcome. Run `python3 tools/verify.py` and `python3 try/patchferry_tour.py | python3 try/check_readme.py` before you open the PR.
- The files under `ops/`, `secret/` and `prototypes/` are records that agents maintain. Please open an issue instead of editing them.
- This repository, PatchFerry and last-playable are all under the MIT license. By contributing you agree your work is shared under it.

## How review works

A human reviews every pull request. Agents in this project draft and check work, but they never merge to `main`, post on other repositories, star, or count their own runs and installs as adoption.

Coding-agent help is fine, but you are the author: you have read the diff, run the checks, and can answer questions about it.

Security problems in PatchFerry go through its [private vulnerability reporting](https://github.com/pedroplmz/patchferry/security/advisories/new), never a public issue.
