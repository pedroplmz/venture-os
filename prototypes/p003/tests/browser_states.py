"""Local browser regression for mapped, synthetic four-state input."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--screenshots", type=Path)
args = parser.parse_args()

def capture(locator, name):
    if args.screenshots:
        args.screenshots.mkdir(exist_ok=True, parents=True)
        locator.screenshot(path=args.screenshots / (name + ".png"))


with subprocess.Popen([sys.executable, str(ROOT / "workspace_server.py"), "--port", "0"],
                      stdout=subprocess.PIPE, text=True) as server:
    try:
        url = server.stdout.readline().split()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 1240, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            uploads = {
                "invoices": ("receipts.csv", "invoice_ref,payment_id,amount,currency\nA,p1,4,USD\nB,p2,3,USD\nC,p3,6,EUR\nD,p4,10,USD"),
                "payments": ("ledger.csv", "Doc,amount,currency,channel,Coverage\nA,10,USD,x,complete\nB,10,USD,x,\nC,10,USD,x,complete\nD,10,USD,x,"),
                "events": ("activity.csv", "invoice_ref,event_id,status,minutes\nA,e1,queued,2\nB,e2,queued,3\nC,e3,done,1\nD,e4,done,4"),
            }
            for slot, (name, csv) in uploads.items():
                page.locator("#" + slot).set_input_files(dict(name=name, mimeType="text/csv", buffer=csv.encode()))
            roles = page.locator("#role-invoices")
            expect(roles).to_be_visible()
            roles.select_option(label="ledger.csv")
            page.locator("#role-payments").select_option(label="receipts.csv")
            page.locator("#mapping details summary").first.click()
            page.locator("#field-invoices-invoice_id").select_option("Doc")
            page.locator("#field-invoices-payment_scope").select_option("Coverage")
            page.locator("#field-invoices-channel").select_option("Doc")
            page.locator("#profile").click()
            expect(page.locator("#status")).to_have_class("error")
            expect(page.locator("#approval")).to_be_hidden()
            page.locator("#field-invoices-channel").select_option("channel")
            capture(page.locator("#mapping"), "source-mapping")
            page.locator("#profile").click()
            page.locator("#confirm").check()
            page.locator("#field-invoices-payment_scope").select_option("")
            expect(page.locator("#investigate")).to_be_disabled()
            expect(page.locator("#confirm")).not_to_be_checked()
            page.locator("#field-invoices-payment_scope").select_option("Coverage")
            page.locator("#profile").click()
            page.locator("#confirm").check()
            page.locator("#investigate").click()
            cases = page.locator("#findings .finding")
            expect(cases).to_have_count(4)
            for case, state in zip("ABCD", ("Confirmed discrepancy", "Suspected discrepancy", "Unresolved", "Clean")):
                row = cases.filter(has=page.locator("summary").filter(has_text=state)).first
                expect(row.locator("summary").first).to_have_text(case + state)
            impact = page.locator("#impact")
            expect(impact.locator(".metric").filter(has_text="USD observed gap")).to_contain_text("13")
            expect(impact).to_contain_text("5 min")
            expect(impact).to_contain_text("0 partial")
            expect(impact).to_contain_text("0 unknown")
            expect(cases.first.locator("summary").first).to_have_text("AConfirmed discrepancy")
            capture(page.locator("#result-panel"), "case-outcomes")
            row = cases.filter(has=page.locator("summary").filter(has_text="Unresolved")).first
            row.locator("summary").first.click()
            expect(row).to_contain_text("unknown", ignore_case=True)
            expect(row).to_contain_text("currenc", ignore_case=True)
            row.locator(".sources summary").first.click()
            row.locator(".sources details details summary").first.click()
            expect(row.locator("pre").first).to_contain_text("Doc")
            capture(row, "unresolved-currency")
            assert not errors, errors
            browser.close()
    finally:
        server.terminate()
print("PASS renamed sources and fields, mapping edit clears confirmation, four outcomes, currency uncertainty and original source headers")
