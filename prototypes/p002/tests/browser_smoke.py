"""Run separately with installed Playwright and chromium."""
import csv
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(
        [sys.executable, str(ROOT/'app.py'), '--port','0'], stdout=subprocess.PIPE, text=True) as server:
    try:
        url = server.stdout.readline().split()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
            page = browser.new_page()
            page.goto(url)
            page.get_by_role('button',name='Load sample').click(timeout=3000)
            expect(page.locator('#expected-preview')).to_contain_text('4 rows')
            for kind in ('expected','observed'):
                raw=(ROOT/'samples'/f'{kind}.csv').read_text().replace(',key,',',reference,')
                if kind=='observed':
                    raw += 'North,invoice,INV-104,NaN,USD,2026-10-05T09:00Z,P-99\n'
                page.locator('#'+kind).set_input_files(dict(name=f'{kind}-custom.csv',mimeType='text/csv',buffer=raw.encode()))
                expect(page.locator('#'+kind+'-preview')).to_contain_text('reference')
                page.locator('#'+kind+'-key').select_option('reference')
            page.locator('#rule').select_option('allocate')
            page.locator('#cutoff').fill('2026-11-01T00:00Z')
            page.get_by_role('button',name='Investigate',exact=True).click()
            expect(page.locator('#results')).to_contain_text('invalid')
            page.locator('#filter').select_option('clean')
            expect(page.locator('#results details')).to_have_count(1)
            page.locator('#results summary').click()
            expect(page.locator('#results')).to_contain_text('Allocated 100.00 · Residual 0.00 USD')
            expect(page.locator('#results')).to_contain_text('P-12')
            page.locator('#filter').select_option('partial')
            expect(page.locator('#results details')).to_have_count(1)
            page.locator('#results summary').click()
            expect(page.locator('#results')).to_contain_text('observed.csv:4')
            expect(page.locator('#results')).to_contain_text('Residual 5')
            for fmt in ('CSV','JSON'):
                with page.expect_download() as download:
                    page.get_by_role('button',name='Export '+fmt).click()
                data=Path(download.value.path()).read_text(encoding='utf-8-sig')
                rows=json.loads(data) if fmt=='JSON' else list(csv.DictReader(io.StringIO(data)))
                assert len(rows)==1 and rows[0]['residual']=='5' and rows[0]['allocated']=='7'
                evidence=rows[0]['evidence']
                if fmt=='CSV': evidence=json.loads(evidence)
                assert len(evidence)==3 and evidence[1]['original']['reference']=='ORD-205'
            page.set_viewport_size(dict(width=390,height=844))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('#observed').set_input_files(dict(name='broken.csv',mimeType='text/csv',buffer=b'a,b\n"broken'))
            expect(page.locator('#observed-preview')).to_contain_text('CSV syntax')
            page.get_by_role('button',name='Investigate',exact=True).click()
            expect(page.locator('#message')).to_contain_text('Choose both CSVs')
            expect(page.locator('#json')).to_be_disabled()
            print('Chromium PASS: sample, 2 uploads, renamed keys, explicit allocation, invalid, filter, 3 evidence rows, residual 5, CSV + JSON, mobile width.')
            browser.close()
    finally:
        server.terminate()
