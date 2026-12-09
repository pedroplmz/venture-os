# P001 · Operations exception queue

Open `prototypes/p001/sample/report.html` directly in a browser. Select a workflow and status, then expand **Source rows** to trace a decision. The sample includes 24 synthetic cases and CSV/JSON exports.

From the repository root, macOS/Linux (Python 3.8+):

```sh
python3 prototypes/p001/demo.py
python3 -m unittest discover -s prototypes/p001/tests -v
python3 prototypes/p001/bench.py
```

Windows (PowerShell):

```powershell
py -3 prototypes/p001/demo.py
py -3 -m unittest discover -s prototypes/p001/tests -v
py -3 prototypes/p001/bench.py
Start-Process prototypes/p001/sample/report.html
```

The default cutoff is 2026-12-09T12:00:00Z. Override with `--as-of` (timezone required), `--events` and `--out`. Use a dedicated output directory. The adapter reads UTF-8 CSV, checks the exact header, positive decimal money or whole units, and timezone-aware timestamps. Structural CSV errors abort. Source references use the ending physical line number. The engine groups by workflow and exact key, ignores future events, compares due times inclusively, and proposes an owner and action. Invalid evidence takes priority. Missing or nonunique expectations need review. Equal value/unit/time repeated on one key raises a duplicate alert. Distinct multiple observations need manual allocation. Only an exact single valid observation can clear a case. These shared rules apply to both money and goods, with workflow-specific units and discrepancy actions.

## Trace five sample decisions

All references are to fixtures/events.csv, all times UTC.

| Case | Original evidence | Decision |
|---|---|---|
| I-101 | Lines 3–4 expect USD 71.07 and record USD 2 on Dec 6 | Partial payment. Accounts receivable checks USD 69.07 outstanding. |
| O-102 | Lines 28–30 expect 12 units and record 12 twice at noon Dec 6 | Suspected duplicate. Fulfillment verifies replay versus two shipments. |
| O-104 | Lines 33–34 expect 14 units by noon Dec 7 and record 14 at noon Dec 8 | Late by one day. Fulfillment checks dispatch timing. |
| I-108 | Lines 17–19 contain two USD 78.07 expectations under one key and one payment | Ambiguous. Resolve the key before allocation. |
| I-105 | Lines 12–13 record USD 75.07 at the exact deadline for USD 75.07 | Clean control. |

## Evaluation

The 24 development labels and 130 held-out labels are separate files. The held-out set has 13 repeated scenario families per workflow and different IDs and values. It includes offset-equivalent timestamps, observations predating expectations and mixed observation amounts. Labels are used only by tests and scoring. Benchmark invocation: `python3 prototypes/p001/bench.py`. First measured CSV parse and investigation took 0.003961 seconds for both workflows combined, excluding label loading, scoring and rendering.

| Workflow | Cases | TP | TN | FP | FN | Ambiguous | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Invoice | 65 | 40 | 15 | 0 | 0 | 10 | 100% | 100% |
| Order | 65 | 40 | 15 | 0 | 0 | 10 | 100% | 100% |

Positive means actionable exception (including invalid data). Clean and pending are negative. Labeled ambiguous cases are scored separately: 20/20 flagged. Exact status mismatches: none. No false confirmations observed. Repeated synthetic families limit generalization. Escaped source text was checked through the CLI. Three CLI tests failed before implementation and passed afterward. Chromium exercised both selectors, evidence expansion, empty results and reset against the exact HTML source with zero requests. Managed Chromium blocked direct file navigation, so double-click launch remains unverified. Windows and macOS were not available.

Delivery would require authorized read-only source exports, stable workflow-scoped keys, known deadlines/timezones, unit conventions, and owners able to resolve exceptions. A clean match assumes complete evidence. Distinct legitimate installments or split shipments require manual review. Source coverage, real exception rates and review effort remain unknown. Incremental cash spend was $0. One next capability: explicit allocation of split observations to a single expectation.
