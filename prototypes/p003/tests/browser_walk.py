"""Run in a checkout or extracted bundle with Chromium and Playwright installed."""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--screenshots', type=Path)
args = parser.parse_args()
if args.screenshots:
    args.screenshots.mkdir(parents=True, exist_ok=True)


def capture(locator, name):
    if args.screenshots:
        locator.screenshot(path=args.screenshots / (name + '.png'))


sources = sorted((ROOT / 'samples').glob('*.csv'))
def hashes():
    return [hashlib.sha256(path.read_bytes()).hexdigest() for path in sources]


before = hashes()
with subprocess.Popen([sys.executable, str(ROOT/'workspace_server.py'), '--port', '0'],
                      stdout=subprocess.PIPE, text=True) as server:
    try:
        url = server.stdout.readline().split()[1]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
            page = browser.new_page(viewport={'width': 1240, 'height': 900})
            errors, external = [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda req: external.append(req.url) if not req.url.startswith(url+'/') else None)
            page.goto(url)
            expect(page.locator('#profile')).to_be_disabled()
            page.locator('#sample').click()
            expect(page.locator('#events-state')).to_contain_text('synthetic')
            for source in sources:
                page.locator('#'+source.stem).set_input_files(source)
                expect(page.locator('#'+source.stem+'-state')).to_contain_text('bytes')
            page.locator('#profile').click()
            expect(page.locator('#profiles')).to_contain_text('Invoices')
            page.locator('#profiles details summary').first.click()
            capture(page.locator('#profile-panel'), 'data-profile')
            page.locator('#payments-left').select_option('batch')
            page.locator('#payments-right').select_option('batch')
            expect(page.locator('#payments-evidence')).to_contain_text('many-to-many')
            page.locator('#payments-left').select_option('invoice_id')
            page.locator('#payments-right').select_option('invoice_ref')
            expect(page.locator('#payments-evidence')).to_contain_text('shared keys')
            expect(page.locator('#investigate')).to_be_disabled()
            page.locator('#confirm').focus()
            page.keyboard.press('Space')
            expect(page.locator('#confirm')).to_be_checked()
            capture(page.locator('#key-panel'), 'confirmed-relationships')
            page.locator('#investigate').click()
            finding = page.locator('#findings details.finding').filter(has_text='INV-101').first
            finding.locator('summary').first.click()
            expect(finding).to_contain_text('45')
            expect(finding).to_contain_text('blocked', ignore_case=True)
            expect(finding).to_contain_text('retry', ignore_case=True)
            expect(finding).to_contain_text('unexposed')
            block, retry = finding.locator('.evidence').all()
            expect(block).to_contain_text('Positive association')
            expect(retry).to_contain_text('Negative association')
            expect(retry).to_contain_text('-16.7 percentage points')
            expect(retry).to_contain_text('Observed comparison')
            expect(retry).not_to_contain_text('Supporting evidence')
            expect(retry.get_by_role('heading').first).to_contain_text('shortfalls?')
            capture(finding, 'invoice-investigation')
            source_panel = finding.locator('.sources > details').first
            source_panel.locator('summary').click()
            original = source_panel.locator('details').first
            original.locator('summary').click()
            expect(original.locator('pre')).to_be_visible()
            expect(original.locator('pre')).to_contain_text('INV-101')
            capture(source_panel, 'original-source')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('#events').set_input_files(dict(name='broken.csv',mimeType='text/csv',buffer=b'a,b\n"broken'))
            expect(page.locator('#findings')).to_be_empty()
            page.locator('#profile').click()
            expect(page.locator('#status')).to_contain_text('CSV syntax')
            # Exercise a valid import with a hostile-looking literal key and a settled balance.
            literal = '<img src=x onerror=alert(1)>'
            clean = {
                'invoices': 'invoice_id,amount,currency,channel\n' + literal + ',1,USD,portal',
                'payments': 'invoice_ref,payment_id,amount,currency\n' + literal + ',p1,1,USD',
                'events': 'invoice_ref,event_id,status,minutes\n' + literal + ',e1,ok,2',
            }
            for role, content in clean.items():
                page.locator('#'+role).set_input_files(dict(name=role+'.csv', mimeType='text/csv', buffer=content.encode()))
            page.locator('#profile').click()
            page.locator('#confirm').check()
            page.locator('#investigate').click()
            expect(page.locator('#findings')).to_contain_text('No measured positive shortfalls')
            changed = clean['invoices'].replace(',1,USD,portal', ',2,USD,portal')
            page.locator('#invoices').set_input_files(dict(name='invoices.csv', mimeType='text/csv', buffer=changed.encode()))
            page.locator('#profile').click()
            page.locator('#confirm').check()
            page.locator('#investigate').click()
            expect(page.locator('#findings')).to_contain_text(literal)
            expect(page.locator('#findings img')).to_have_count(0)
            assert not errors, errors
            assert not external, external
            browser.close()
    finally:
        server.terminate()
assert hashes() == before
print('PASS guided sample, three uploads, profile, many-to-many override, keyboard confirmation, finding and controls, source records, responsive width, invalid import, original CSV hashes, zero external requests.')
