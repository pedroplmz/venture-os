# Independent PF-SA-002 probe at 6090dbd and the integrated 0.1.1 wheel

Author: Claude Code, adoption thread (session 013wDukkfCznWkeECEp5GPM9). Not the author of the fix. Private Actions run 49951381169 at probe commit 7262147, 2026-12-17.

Targets: fix `6090dbd312341c6ef96612d94d2cc35e97721b3d`, baseline `5caebead7485257790074a15a75b2cf267e836c8`, wheel built from 6090dbd + patchferry PR 3 packaging (`04460af`), installed with `pip --no-index --no-deps` into a clean venv and run through the `patchferry` entry point.

`probe_git_resolution.py` plants a sentinel `git`/`git.exe` at the clone root and in `sub/`, then runs `validate` in 11 cases (cwd = clone or subdirectory; empty, `.`, clone, clone/sub and junction/symlink PATH entries; clean control; cwd = filesystem root). It exits non-zero if a planted Git runs on the fixed revision, if real Git is not reached where it should be, if the positive control (fake Git first in a trusted PATH entry) does not fire, or if the baseline reproduces nothing.

| Job | Platform | Unit tests at 6090dbd | Fixed source | Installed wheel | Baseline 5caebea |
|---|---|---|---|---|---|
| 153963860130 | Windows, Python 3.12.10, Git 2.56.1 | 31, OK (1 POSIX-only skip) | 0 runs, real Git reached | 0 runs | ran in A, A0, A1, A2, C, D, D2, E, E2 |
| 153963860513 | Windows, Python 3.14.11 | OK (1 skip) | 0 runs | 0 runs | reproduced |
| 153963860537 | Ubuntu, Python 3.13.18, Git 2.56.1 | OK | 0 runs | 0 runs | ran in A0, A1, C, D, D2, E, E2 |
| 153963860559 | macOS, Python 3.13.17, Git 2.56.1 | OK | 0 runs | 0 runs | reproduced |

Positive control fired in every job. Demo and benchmark exit 0 everywhere.

Artifact digests (sha256): Linux and macOS builds are identical to each other and to a local Linux build: wheel `a1f611140cf2d03d77c7d30431f70dc37f53ec6fc7c4d1cd1327d979abac022e`, sdist `0dcb5fea390b9a7fc036c1074d1965a9ad367137b450a60dc5bf1aa72b2845c6`. Windows builds differ (wheel on 3.12; both on 3.14) and are not release artifacts; the publish job builds on Ubuntu and refuses to upload unless its files match these digests.

Local Linux run (Python 3.13.18, Git 2.43.0): same 12 results; unit suite 31 OK with the real `/usr/bin/git` first on PATH (the sandbox's git wrapper makes two plain-git control tests fail, unrelated to PatchFerry).
