# Open Ledgerdesk locally

Extract the whole ZIP. On Windows with Python 3.9+ available as `python`,
double-click **Open Ledgerdesk.cmd**. Keep the terminal open while working.
The browser opens on a free local port. Press Ctrl+C when finished.

For manual startup, open a terminal in the folder containing this file.
With Python 3.9 or newer, run:

- Windows: `py -3 prototypes/p003/workspace_server.py`
- macOS or Linux: `python3 prototypes/p003/workspace_server.py`

Open http://127.0.0.1:8766/ in your browser. Press Ctrl+C in the terminal to stop.

Choose **Load synthetic routing sample**. Review the invoice_id → invoice_ref pair for payments and events, check the confirmation box, then choose **Investigate**. Open a finding, expand **Source rows**, and select a row to see its original CSV values.

The USD 70 observed gap includes USD 40 confirmed shortfall and USD 30 suspected shortfall. Review the confirmed amount for collections. It does not establish collectible debt. Route the separate USD 12 overpayment and USD 25 unapplied payment to cash application. Invoice D has incompatible currency evidence and no attributed amount.

To investigate your own files, choose three local CSVs, review their mappings, then choose **Profile datasets**. Selecting the first file clears the sample. See prototypes/p003/README.md for supported columns and limits.
