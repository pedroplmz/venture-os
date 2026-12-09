# Ledgerdesk · P002 local app

Extract the ZIP first. From the extracted folder (or repository root) run one command with Python 3.10 or newer.

**Windows PowerShell**
```powershell
py -3 prototypes/p002/app.py
```

**macOS or Linux**
```sh
python3 prototypes/p002/app.py
```

Open **http://127.0.0.1:8765** in your browser. Leave the terminal open while working. Ctrl+C stops the server. If the port is busy, append `--port 8766` and use the printed address. The runtime uses the Python standard library. Assets are bundled and uploads stay in memory. Refresh clears the workspace. Downloads are saved by your browser.

## Try an investigation

1. Choose **Load sample**. The preview shows four expectations and five observations. To test file import, select both CSVs from `prototypes/p002/samples/` using the two file controls.
2. Open **Column mapping** to inspect exact header matches. For custom headers choose a column for each field. Unmapped or reused required columns prevent investigation.
3. Keep **2026-11-01T00:00Z** for the sample. Run **Investigate** with the single-observation rule. The North invoice and order each have multiple components and require review.
4. Choose **Allocate · explicit component IDs** and investigate again. North INV-101 reconciles USD 64.50 + 35.50 against 100.00. North ORD-205 ships 4 + 3 of 12 units, leaving 5. South INV-101 is late. North INV-104 is missing.
5. Filter to **partial**, expand ORD-205 and inspect the three original rows, owner and next action. Export CSV or JSON to save the visible findings with evidence. CSV formula-like fields are prefixed with an apostrophe for spreadsheet use. JSON preserves original text.

## Input contract

Use synthetic UTF-8 CSVs with unique named headers, at most 512 KiB, 40 columns and 2,000 data rows per file. Expectations require scope, workflow (invoice or order), key, positive value, unit, timestamp and deadline. Observations use the same first six fields and a component ID for allocation. Use timezone-aware ISO timestamps. Money accepts up to 24 integer and 12 fractional digits. Use uppercase three-letter currencies or whole quantities in units of "each". The previews show the first four records. Evidence identifies each input by role and ending physical CSV line, including the header in line numbering.

Scope, workflow and key match exactly. Future dated rows are outside the snapshot. An absent observation becomes missing at the deadline. Once allocation is selected, eligible components apply in full to a single expectation. Residual is expected minus allocated (negative for excess). Components shared across keys in the same scope/workflow, identical timestamp/value signatures, duplicate expectations, mixed units and invalid observations require review. No proportional allocation across expectations. Ordinary matching delegates to P001. Source completeness and performance on real data remain unmeasured.
