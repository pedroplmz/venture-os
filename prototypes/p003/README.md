# Ledgerdesk · Investigation workspace

From the repository root or the extracted ZIP directory, start the local server with Python 3.9 or newer. No install step or account is required.

| Platform | Command |
| --- | --- |
| Windows PowerShell | `py -3 prototypes/p003/workspace_server.py` |
| macOS / Linux | `python3 prototypes/p003/workspace_server.py` |

Open **http://127.0.0.1:8766/** in a browser. Use Ctrl+C in the terminal to stop. If the port is occupied, append `--port 8767` and open the address printed in the terminal.

## Reproduce the investigation

1. Choose the three CSVs from `prototypes/p003/samples/` in their matching invoice, payment and event inputs. The guided sample uses the same files.
2. Profile the files. Review coverage and duplicate counts, and compare each proposed relationship with other columns. For the sample, choose invoice_id → invoice_ref in both relationships.
3. Confirm the relationships and run the investigation. Open a finding and follow its source references to the corresponding CSV records. Read the competing evidence and falsification test before interpreting an event as a possible explanation.
4. Review the currency-specific shortfalls, measured minutes and unattributed records. A missing downstream record leaves the amount unresolved. A recorded shortfall measures the supplied snapshot only.

## Reproduce checks offline

From the same directory use `python3 -m unittest discover -s prototypes/p003/tests` and `python3 prototypes/p003/benchmark.py`. On Windows substitute `py -3` for `python3`. In a checkout, build a fresh archive with `python3 prototypes/p003/package_app.py ledgerdesk-p003.zip`. Browser verification additionally uses preinstalled Playwright and Chromium. Both are optional for running the app.

## Local data handling

The app serves bundled assets on loopback. CSVs stay in browser memory and local requests. The server processes each request in memory and does not persist uploads. Refresh clears the browser workspace. Only file data supplied for this investigation and the explicit join choices are inputs. The package reuses P002's CSV parser, response/security headers and loopback host validation. P001 remains a transitive dependency of the P002 module. P001 and P002 in the repository can still be run with their original commands.

For the browser walkthrough, run `python3 prototypes/p003/tests/browser_walk.py` from the repository or ZIP root. To capture a new set of PNGs, append `--screenshots /path/to/output`. Existing Chromium captures are in `prototypes/p003/evidence/`.

In the guided fixture, expand **INV-101**. The invoice is 100 USD and its distinct payment is 55 USD, leaving 45 USD. Its two recorded events total 25 minutes. Within its channel, 3/3 invoices with a block had a shortfall versus 0/4 without one. Retry also appears on this invoice, but its channel-specific difference is negative. Expand **Source rows** under the calculation or either hypothesis, then expand a row to read its original fields.

### CSV contract

| Role | Required columns | Optional unit field |
| --- | --- | --- |
| Invoices | invoice_id, amount, currency, channel | amount_unit (major) |
| Payments | payment_id, amount, currency, plus a chosen reference column | amount_unit (major) |
| Events | event_id, status, minutes, plus a chosen reference column | duration_unit (minutes) |

Use UTF-8 CSVs with at most 2,000 rows per file, 40 uniquely named columns, 512 KiB per file and 2,048 characters per data cell. Each dataset needs at least one row. Additional columns can serve as keys or evidence. Amounts and durations accept unsigned decimal values with up to 16 integer digits and six decimals. Supported hypothesis signals are blocked and retry. Columns and matching keys are case-sensitive. Source references use the role and physical ending line number in the CSV, including the header.

The evaluation report is in `prototypes/p003/evaluation/README.md`. Windows and macOS launch instructions were syntax-reviewed. Runtime and browser checks used Linux.
