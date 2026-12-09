# P002 verification record

Baseline main: 4c4d0b2ac1331eed0efbf905820de86748846261. Tests run on Linux with preinstalled Python 3.12, Chromium and Playwright. No installs.

From the repository root:
```sh
python3 -m unittest discover -s prototypes/p002/tests -v
python3 prototypes/p002/tests/browser_smoke.py
python3 -m unittest discover -s prototypes/p001/tests -v
python3 prototypes/p001/bench.py
python3 secret/check.py
python3 prototypes/p002/app.py
```

- First adapter run failed during test collection with missing investigation module. The first seven cases subsequently passed. A new cross-key replay regression then failed with expected duplicate, actual clean under single-observation matching. After checking mapped component identities in both modes all nine cases passed.
- First Chromium run failed at navigation with an empty response before the UI assets existed. The final browser script started the local app, loaded the sample, selected two generated CSV files via the file inputs, mapped renamed reference fields, configured allocation and cutoff, and invoked Investigate. It checked an invalid amount, a fully allocated USD 100.00 invoice, a partial order with 7 units allocated and 5 outstanding, and three original evidence rows in both filtered downloads. A malformed replacement CSV invalidated prior exports and blocked investigation. At 390 CSS pixels the document fit the viewport.
- All three P001 CLI regressions passed. Held-out benchmark returned 130 findings for 130 labels, ten ambiguous per workflow and zero false positives or false negatives on scored cases. One measured parse/investigation run took 0.002679 seconds.
- Offline check returned 1 run, 0 observations, 0 hypotheses. Default launch returned HTTP 200 and the workspace title at 127.0.0.1:8765.
- Native Windows and macOS launch, production data, and real user outcomes were not tested. Browser automation is optional and uses preinstalled Playwright and chromium. The application requires neither.
