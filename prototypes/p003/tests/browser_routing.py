"""Verify fresh synthetic CSV routing through the actual browser UI."""
import shutil
import subprocess
import sys

from playwright.sync_api import expect, sync_playwright
from test_routing import REQUEST, ROOT

with subprocess.Popen([sys.executable, str(ROOT / "workspace_server.py"), "--port", "0"],
                      stdout=subprocess.PIPE, text=True) as server:
    try:
        url = server.stdout.readline().split()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page(viewport={"width": 390, "height": 844})
            errors, external = [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("request", lambda req: external.append(req.url) if not req.url.startswith(url + "/") else None)
            page.goto(url)
            for role, csv in REQUEST["files"].items():
                page.locator("#" + role).set_input_files(
                    dict(name=role + ".csv", mimeType="text/csv", buffer=csv.encode()))
            page.locator("#profile").click()
            for role in ("payments", "events"):
                page.locator(f"#{role}-left").select_option("invoice_id")
                page.locator(f"#{role}-right").select_option("invoice_ref")
            page.locator("#confirm").check()
            page.locator("#investigate").click()
            impact = page.locator("#impact")
            for label, value in (("USD confirmed shortfall", "40"), ("USD observed gap", "70"),
                                 ("USD suspected shortfall", "30"), ("USD overpayments", "12")):
                expect(impact.locator(".metric").filter(has_text=label).locator("strong")).to_have_text(value)
            for queue, expected in (("collections_review", ["AConfirmed discrepancy"]),
                                    ("cash_application", ["BConfirmed discrepancy"]),
                                    ("evidence_review", ["CSuspected discrepancy", "DUnresolved"]),
                                    ("no_action", ["EClean"])):
                expect(page.locator(f'[data-queue="{queue}"] .finding > summary')).to_have_text(expected)
            unresolved = page.locator('.finding[data-state="unresolved"]')
            unresolved.locator("summary").first.click()
            expect(unresolved).to_contain_text("Amount unknown.")
            payment = page.locator('[data-queue="unapplied_payment"] .evidence')
            expect(payment).to_have_count(1)
            expect(payment).to_contain_text("25 USD")
            payment.locator(".sources > details > summary").first.click()
            payment.locator(".sources details details summary").first.click()
            expect(payment.locator("pre")).to_contain_text("p6")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors and not external, (errors, external)
            browser.close()
    finally:
        server.terminate()
print("PASS synthetic routing, totals, source evidence, mobile width and zero external requests")
