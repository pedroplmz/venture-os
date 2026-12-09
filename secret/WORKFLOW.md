# Discovery records and decisions

1. Assign a new R-number in records/runs.csv for each attempt. Keep earlier attempts. Record ISO date, mission, owner, outcome (complete, partial or blocked), output path, blocker, next action and actual usage or unknown. For retries refer to the prior run in next action or output notes. One writer updates the branch at a time.
2. Use one E-number per observation in records/evidence.csv. Supply run ID, M001 lane (supervision, attribution, operations), public URL, published date or unknown, access date, original account/event key, type (primary or secondary), direction (supports, contradicts or context), buyer role, workflow, paraphrase, workaround and known cost. Use unknown for missing facts. Reposts and syndicated studies share an origin key. Count distinct original primary accounts per lane and across lanes. A press release, a summary or a vendor benchmark alone cannot qualify a buyer claim. Preserve contrary findings.
3. Use one H-number per falsifiable buyer claim in records/hypotheses.csv. Record run, buyer, claim, cheapest permitted test, predeclared observable kill threshold, space-separated E-IDs and status (open, supported, refuted or inconclusive). Leave IDs empty for an untested claim. Record new evidence before changing status. Git history preserves revisions. Unsupported or refuted claims return to research or close.
4. Draft up to five opportunity briefs under research/ using the opportunity template. For each dimension record points, evidence IDs and a sentence explaining the rating. An unknown receives zero and an explicit unknown label. Use the anchors below.

| Dimension | Weight | Evidence to rate |
|---|---:|---|
| Pain | 20 | Recurrence, time lost or cost per event |
| Payment | 20 | Existing spend or observable budget commitment for the job |
| Reachability | 15 | Specific accessible channel to the target buyer |
| Alternative gap | 15 | Observed failure of current substitute in this workflow |
| Feasibility | 15 | Bounded solo test with accessible non-sensitive inputs |
| Timing | 10 | Dated change that makes the workflow newly tractable |
| Founder fit | 5 | Relevant capability, access or experience the founder confirms |

Use 0 for unknown or contradicted, 1 for a plausible inference, 2 for indirect documented support, 3 for one direct observation, 4 for independent corroboration and 5 for corroboration with a measured outcome. Apply these anchors per dimension. Total out of 100 is the sum of weight × points / 5. Confidence is low with fewer than two independent primary origins, medium with two or more, and high only with three or more plus observed payment and a checked alternative. Unresolved material contradictions cap confidence at low.

5. Hold candidates lacking independent primary support (minimum two distinct origins for the buyer/job), a reachable channel, a checked substitute or a safe test. Record searched counterevidence and unresolved risks. Reject on a met kill condition. Rank eligible briefs by total, then confidence, and disclose ties. Submit at most three for review. Founder records any stage transition in DECISIONS.md before interviews or prototype work.
6. Run python3 secret/check.py. Review source independence, evidence quality, scoring and permissions by hand. File the briefing and close the run even when zero candidates qualify.
