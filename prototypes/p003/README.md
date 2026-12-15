# Ledgerdesk · Investigation workspace

From the repository root or extracted ZIP, run the following with Python 3.9 or newer. The app uses the standard library and runs on loopback.

```sh
python3 prototypes/p003/workspace_server.py
```

On Windows use `py -3` in place of `python3`. Open **http://127.0.0.1:8766/**. Use `--port 8767` if needed. Ctrl+C stops the server.

## Investigate a snapshot

Load the synthetic routing sample to profile it automatically and review its two preselected keys. For manual import, select three UTF-8 CSVs. Assign each file its role, map renamed fields, then profile the datasets. Inspect missing values, duplicate keys, overlap and cardinality. For the guided sample choose invoice_id → invoice_ref for both downstream roles. Confirm the relationships and investigate. Expand a case and its source rows to inspect the original CSV values. Mappings and input changes require fresh confirmation.

| Role | Required semantic fields | Optional analysis fields |
| --- | --- | --- |
| Invoice | invoice_id, amount, currency | channel, amount_unit, payment_scope |
| Payment | payment_id, amount, currency | amount_unit, payment_time |
| Event | event_id | status, minutes, duration_unit, event_time |

Each downstream file also needs a chosen join column. Data limits are 2,000 records, 40 unique columns, 512 KiB per file and 2,048 characters per cell. A header-only downstream extract represents no supplied records. Amounts and durations accept unsigned decimal strings with up to 16 integer digits and six decimals. Units default to major currency units and minutes. Currency codes must be three uppercase letters. Keys are exact and case-sensitive.

| Outcome | Evidence rule |
| --- | --- |
| Confirmed discrepancy | Same-currency observed payments exceed the invoice, or the invoice explicitly attests complete payment coverage and the distinct total falls short. |
| Suspected discrepancy | Same-currency recorded payments fall short and coverage is unknown or partial. The observed gap can shrink as further payments arrive. |
| Unresolved | Available evidence cannot measure a reliable gap. Examples include missing payment evidence without coverage, incompatible currencies and conflicting identities. |
| Clean | Distinct measured payments reconcile to the invoice in the supplied snapshot. |

Set invoice `payment_scope` to `complete` only when the payment extract covers that invoice, including relevant payments through the intended cutoff. An unverified absence has unknown value. A blank payment join key leaves ownership uncertain across invoices. A named reference outside the invoice population also blocks a conclusion based solely on absence, while independently linked sums remain measurable. Money stays in its original currency. The observed gap is confirmed plus suspected shortfalls. The workspace also reports those totals separately by currency, and shows overpayments as a separate positive magnitude. None of these is a determination of collectible debt. A signed case amount is invoice minus recorded payments. A negative value indicates an overpayment. Confirmed shortfalls go to collections review; excess goes to cash application; suspected and unresolved cases go to evidence review; clean cases need no action. Valid distinct payments with a named reference absent from the input get a separate unapplied-payment queue, not an invoice adjustment. Ambiguous or invalid payment rows are routed to evidence review with no attributed amount.

The app compares observed status values among cases with usable event evidence. It prefers a same-currency, same-channel comparison when both exposed and unexposed observations exist, then falls back to the currency cohort. Each candidate includes counterexamples, group sizes, uncertainty and traceable records. Offset-aware event_time and payment_time values permit ordering against all observed payments. Later events are weaker explanations. A frequency contrast can reflect workflow mix, incomplete records or chance. It cannot establish causality. In the original CSV examples in the samples folder, expand INV-101 to compare the block and retry evidence.

## Batch interface · schema 1.0

From the repository or ZIP root, run the author-generated, renamed-column example. Shell redirection below works in a POSIX shell or Windows Command Prompt.

```sh
python3 prototypes/p003/batch.py < prototypes/p003/dev/request.json > report.json
```

In PowerShell, use `Get-Content -Raw prototypes/p003/dev/request.json | py -3 prototypes/p003/batch.py`. The command accepts one request containing one or more invoice cases, calls the same investigation handler as the browser, and emits one JSON object. Invalid input exits 2 with a JSON error on stderr.

- `files` maps three source aliases to CSV strings. Default aliases are invoices, payments and events.
- Optional `mapping.roles` maps semantic roles to source aliases. Optional `mapping.columns` maps a role to {semantic field name → original header}. Unmapped columns retain their names.
- `keys` maps payments and events to [invoice column, downstream column], using post-mapping names. `confirmed` must be true.
- Output contains `schema_version`, `cases` sorted by `case_id`, `source_records`, `source_mapping` and `elapsed_ms` (handler wall time). Supply a unique neutral invoice ID for stable case identity across imports. Missing identities use a row-based fallback.
- Each case contains `case_id`, `state` (confirmed_discrepancy, suspected_discrepancy, unresolved or clean), `rule`, `sources`, `amount`, `currency` and ranked `hypotheses`. Unknown amounts/currencies are JSON null. Measured amounts are decimal strings.
- Each hypothesis identifies its outcome direction (shortfall or excess) and has a machine-readable `feature` with `field` and `value`, cohort counts in `comparison`, `score` (risk difference or null), `time_order`, competing `alternatives`, `uncertainty` and `sources`. Ordering compares observed event and payment times, not an inferred due date.
- A source reference takes the form role:line. The number is the physical ending CSV line. `source_records` contains original column names and values, and `source_mapping[role]` identifies the file and original column names.

## Development checks

In a checkout, run `python3 -B -m unittest discover -s prototypes/p003/tests`. Run `python3 prototypes/p003/tests/browser_walk.py` and `python3 prototypes/p003/tests/browser_states.py` with Chromium and Python Playwright installed. Build the portable app with `python3 prototypes/p003/package_app.py ledgerdesk-p003.1.zip`. The ZIP includes the local server, its baseline dependencies, web assets, synthetic samples, batch example, and screenshots. The repository retains the legacy regression suite.

Uploads stay in browser memory and local requests. The server processes requests in memory. Refresh clears the browser workspace. Windows and macOS commands have not been runtime-tested.

Batch reports retain the existing case states and signed amounts. The additive disposition fields, separate payment exceptions, summary and exclusions match the workspace API.
