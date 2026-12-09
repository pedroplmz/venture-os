import argparse
import csv
import json
from html import escape
from pathlib import Path

from adapter import instant, load
from engine import investigate

ROOT = Path(__file__).resolve().parent
AS_OF = '2026-12-09T12:00:00Z'


def report(rows, cutoff):
    def options(field):
        return ''.join(f'<option>{escape(v)}</option>' for v in sorted({r[field] for r in rows}))

    body = []
    for row in rows:
        cells = ''.join(f'<td>{escape(row[k])}</td>' for k in ('workflow', 'key', 'status', 'owner', 'action'))
        evidence = escape(json.dumps(row['evidence'], ensure_ascii=False, indent=2))
        body.append(f'<tr>{cells}<td><details><summary>Source rows</summary><pre>{evidence}</pre></details></td></tr>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Operations exception queue</title><style>
body{{font:16px system-ui;color:#183330;margin:4vw}}table{{border-collapse:collapse;width:100%}}
td,th{{padding:.65rem;border-bottom:1px solid #bccdc9;text-align:left;vertical-align:top}}
select{{padding:.4rem;margin:.4rem}}pre{{white-space:pre-wrap}}summary{{cursor:pointer}}
</style><main><h1>Operations exception queue</h1><p>Synthetic evidence as of {escape(cutoff)}.
Exact keys only. Repeated observations require review. Source completeness and business impact are unknown.</p>
<label>Workflow <select id="workflow"><option value="">All</option>{options('workflow')}</select></label>
<label>Status <select id="status"><option value="">All</option>{options('status')}</select></label>
<p id="count" aria-live="polite"></p><table><thead><tr><th>Workflow</th><th>Key</th><th>Status</th><th>Owner</th><th>Next action</th><th>Evidence</th></tr></thead>
<tbody>{''.join(body)}</tbody></table></main><script>
const workflow=document.querySelector('#workflow'), statusFilter=document.querySelector('#status');
function filter(){{let count=0; for(const row of document.querySelectorAll('tbody tr')){{
row.hidden=(workflow.value && row.cells[0].textContent!==workflow.value)||(statusFilter.value && row.cells[2].textContent!==statusFilter.value);
if(!row.hidden)count++;}} document.querySelector('#count').textContent=count+' cases shown';}}
workflow.onchange=statusFilter.onchange=filter;filter();</script></html>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--events', type=Path, default=ROOT / 'fixtures/events.csv')
    parser.add_argument('--as-of', default=AS_OF)
    parser.add_argument('--out', type=Path, default=ROOT / 'sample')
    args = parser.parse_args()
    try:
        rows = list(investigate(load(args.events), instant(args.as_of)))
        outputs = [args.out / name for name in ('findings.json', 'findings.csv', 'report.html')]
        if args.events.resolve() in {p.resolve() for p in outputs}:
            raise ValueError('Output collides with input')
        args.out.mkdir(parents=True, exist_ok=True)
        outputs[0].write_text(json.dumps(rows, indent=2), encoding='utf8')
        with outputs[1].open('w', newline='', encoding='utf8') as stream:
            writer = csv.DictWriter(stream, lineterminator='\n', fieldnames='workflow key status owner action evidence'.split())
            writer.writeheader()
            for row in rows:
                writer.writerow(dict(row, evidence=json.dumps(row['evidence'])))
        outputs[2].write_text(report(rows, args.as_of), encoding='utf8')
        print(f'{len(rows)} cases: {outputs[2]}')
    except (ValueError, csv.Error, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
