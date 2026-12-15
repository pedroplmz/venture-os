# OSS002 · Adoption evidence for the Claude for OSS path

Records: `OSS002-EVIDENCE` (this folder) and `OSS002-ADOPT` (patchferry `docs/`, `examples/`). Requirements and route live in [`ops/NORTH-STAR.md`](../../ops/NORTH-STAR.md); Dot's [`ecosystem/oss001/`](https://github.com/pedroplmz/venture-os/tree/ecosystem/oss001-adoption-ledger/ecosystem/oss001) stays the narrative ledger and traffic archive. This folder adds a repeatable, machine-readable snapshot that maps each metric to an eligibility track, and the Track F evidence log.

## Take a snapshot

```sh
python3 -I ecosystem/oss002/adoption_snapshot.py pedroplmz/patchferry --maintainer pedroplmz \
  --out ecosystem/oss002/snapshots/pedroplmz-patchferry-$(date -u +%Y%m%dT%H%M%SZ).json
```

Read-only GETs through the authenticated `gh` CLI and pypi.org. Add `--internal <login>` for every Venture-controlled account; the repo owner and `[bot]` accounts are always internal. Weekly cadence, plus one before any application draft. Snapshots are never edited; a correction is a new snapshot.

| Metric | Track | Counts as adoption? |
|---|---|---|
| `pypi_published`, `pypi_downloads_last_month` | A (200k/month) | Downloads yes, once published; this collector cannot reach pypistats, so record them by hand with the exact UTC month |
| `dependent_repos` | A' (500 repos / 100 packages) | Yes, only independent repos with a manifest or lockfile; no API, read by hand |
| `external_contributors_merged_12m` | D (20 in 12 months) | Yes |
| `external_issue_or_pr_authors`, `median_first_response_hours` | D (leading) | Leading signal only |
| `maintainer_merged_prs_elsewhere_12m` | C (100 PRs) | Pedro's own PRs only; search is a lower bound |
| `releases` | E (criticality inputs) | Cadence input, not adoption |
| `stars_external`, `forks_external`, `views_14d`, `clones_14d`, `referrers_14d` | F (context) | No. Discovery only; views and clones include our own QA |

Status is `measured`, `lower_bound` or `unknown`. Unknown is `null`, never 0.

## Baseline (snapshot `20261215T162249Z`)

PatchFerry is not on PyPI, has 0 external stars (the 1 star is `pedroplmz`), 0 forks, 0/0 views and clones in GitHub's 14-day window, 0 external issue or PR authors, 0 external merged contributors, one release (v0.1.0). Dependents and downloads are unknown. No track is met. This matches NS001's baseline.

## Track F evidence log

Track F (Ecosystem Impact, discretionary) is the only realistic route in the next months. A case is written only from entries below. An entry needs all of: an outside person or project (not Venture, not an agent run by Venture), a public link, a date, the PatchFerry version, and what they did with it. Integrations we wrote ourselves, our stars, our clones and anything we asked a friend to do are excluded.

| Date | Who (public handle / project) | What they did | Version | Link | Recorded by |
|---|---|---|---|---|---|
| — | none yet | | | | |

## Integrity rules (terms §2.1, §7)

No bot or second accounts, no contribution padding, no self-stars counted, no paid or swapped engagement, no mass or automated PRs to other repos. Every outreach, post, listing submission, registry publication and the application itself needs Pedro's approval first.
