# Synthetic investigation benchmark

From the repository root, run `python3 prototypes/p003/benchmark.py` (Windows: `py -3 prototypes/p003/benchmark.py`). The command prints every method's confusion matrix, missed and incorrectly flagged case IDs, abstentions, cause hits, and median runtime. It takes no arguments, uses the standard library, and writes no reports.

## Population and split

The guided browser fixture in `../samples/` uses 16 synthetic invoice identities. The benchmark reads three different observed files in `inputs/`. Its 24 invoice rows correspond to 23 distinct identities, with 27 payment rows and 25 event rows. Both fixtures exercise related scenario templates. The benchmark changes identities and face amounts and adds scenarios such as a replay masking a real gap, an approved currency conversion, legitimate installments, an unobserved dispute and simultaneous status signals.

The scoring unit is a distinct invoice. The target is an actionable settlement interruption at the simulated snapshot. Nine of the 23 cases meet this definition. A positive observed balance alone can include an approved credit. The grading file `truth.csv` records the designed cause for each positive. An empty cause identifies a negative. Its annotations also distinguish a designed absence of payment from an incomplete extract. Orphan records have no invoice case and remain visible as unattributed evidence in the workspace.

All three predictors receive only the same three observed CSV strings. The P003 server's sample routes expose the guided CSVs. The benchmark loads labels after prediction, checks prediction stability and checks that the distinct invoice population equals the labeled population. The engine has no training step. The labels are held out from inference. The fixture author knew the design, and the corpora share templates, so this is a controlled engineering check with no independent blind analyst or external validation.

## Methods

* **Simple reconciliation** sums all recorded payment amounts with exactly matching invoice references and flags a positive difference. An empty payment group sums to zero. It ignores currency, replays and event evidence, produces no causes and abstains on malformed numbers. Its mixed-currency arithmetic serves only as a flagging comparator.
* **Manual-analyst proxy** uses a deterministic worksheet procedure. Match references, restrict to invoice currency, consolidate by payment ID, subtract the sum, then inspect statuses on positive residuals. It ranks blocked first and retry second. Empty applicable payments count as zero. This fixed procedure estimates algorithmic coverage, with no human participation or measured analyst time.
* **P003** runs both the profile and confirmed-investigation dispatch paths with the exact invoice and invoice-reference keys. It uses distinct compatible evidence, computes per-channel cohort contrasts when available, ranks hypotheses by measured risk difference and leaves unsupported amounts unattributed. The benchmark supplies the confirmed keys directly. It measures the analysis conditional on this choice.

## Recorded run

Linux x86-64, CPython 3.12.14. Median of 21 timed warm runs after one untimed prediction for each method. Timings include CSV parsing for all methods and both server dispatches for P003. They exclude process startup, browser rendering, file I/O, analyst time and grading. Reruns print fresh timings.

| Method | TP | FP | FN | TN | Precision | Recall | Financial abstentions | Cause hit @1 / @2 | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Simple reconciliation | 8 | 1 | 1 | 13 | 8/9 | 8/9 | 1 | 0/9 · 0/9 | 0.123 |
| Manual-analyst proxy | 9 | 2 | 0 | 12 | 9/11 | 9/9 | 1 | 7/9 · 7/9 | 0.132 |
| P003 | 7 | 1 | 2 | 13 | 7/8 | 7/9 | 4 | 5/9 · 5/9 | 0.986 |

Precision divides true flags by all flags. Recall divides true flags by all nine target cases. A financial abstention still counts as a miss for a positive or a true negative for a negative. Cause hit @k counts target cases whose designed cause appears among the first k candidates. An unflagged case, missing cause or unsupported cause earns zero. A hypothesis hit measures agreement with the fixture design. The observed rows alone cannot establish cause.

## Disagreements and limits

* All three methods flag **BK-913**, which has an approved 12 USD credit absent from all three extracts. P003's snapshot gap is arithmetically correct. It is a false positive for the actionable-interruption target.
* Simple reconciliation misses **BK-1121** because counting a replay twice hides a 70 USD shortfall. Both other methods detect it. P003 ranks retry despite its negative within-channel association. Its presence on the case and its negative association provide conflicting evidence.
* P003 misses **BK-894** (no observed payment) and **BK-1008** (mixed currencies). The two baselines flag both. Treating an empty payment set as zero and summing or filtering currencies happened to help recall in these cases. The proxy also incorrectly flags **BK-1158**, a fully settled authorized conversion whose approval is absent from the extracts.
* P003's four financial abstentions are those three cases plus **BK-951** (corrupt amount). The baselines abstain only on BK-951. P003 flags **BK-875** without a recorded downstream event, and **BK-1046** with a cleared event and no evidence of its designed dispute cause. Neither receives a causal hypothesis.
* In **BK-1084**, retry co-occurs with a designed workflow block. P003 ranks blocked ahead of retry using channel-matched controls. Shift was assigned largely according to channel, and channel affects the designed mix of interruptions. A pooled shift or retry correlation can therefore be misleading. Residual confounding, missing event order, partial feeds and small cells limit interpretation. Inspect the supporting and conflicting source rows before treating any cause as established.
* The measured P003 benchmark totals are **216 USD** and **22 EUR**, plus **162 recorded event minutes** across its flagged cases. These include the approved credit and exclude incompatible or missing evidence. They measure snapshot gaps and recorded event durations. Observed recoveries, labor savings and population-level accuracy were outside this exercise.
