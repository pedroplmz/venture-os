"""In-memory, scoped adapter to P001's investigation engine."""
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'p001'))
from adapter import Event, instant
from engine import ACTIONS, investigate

LIMIT = 512 * 1024
COMMON = 'scope workflow key value unit time'.split()
FIELDS = {'expected': COMMON + ['deadline'], 'observed': COMMON + ['component']}


def parse(raw):
    if not isinstance(raw, str) or len(raw.encode('utf-8')) > LIMIT:
        raise ValueError('Choose a UTF-8 CSV under 512 KiB.')
    reader = csv.reader(io.StringIO(raw.lstrip('\ufeff'), newline=''), strict=True)
    try:
        headers = next(reader, [])
        if not 1 <= len(headers) <= 40 or any(not h.strip() for h in headers) or len(set(headers)) != len(headers):
            raise ValueError('Use 1–40 unique, named columns.')
        rows = []
        for cells in reader:
            if len(cells) != len(headers):
                raise ValueError(f'Line {reader.line_num} has the wrong number of cells.')
            if len(rows) >= 2000 or any(len(c) > 2048 for c in cells):
                raise ValueError('Limit each file to 2,000 rows and cells to 2,048 characters.')
            rows.append((reader.line_num, dict(zip(headers, cells))))
        return headers, rows
    except csv.Error as exc:
        raise ValueError(f'CSV syntax at line {reader.line_num}: {exc}') from exc


def preview(raw):
    headers, rows = parse(raw)
    return dict(headers=headers, count=len(rows), rows=[r for _, r in rows[:4]])


def event_for(row, kind, line):
    event = Event(dict(row, kind=kind), f'{kind}.csv:{line}')
    try:
        event.time = instant(row['time'])
        if any(not row[k].strip() for k in ('scope','key')) or row['workflow'] not in ('order','invoice'):
            raise ValueError('Supply scope, key and invoice/order workflow.')
        if not re.fullmatch(r'[0-9]{1,24}(?:\.[0-9]{1,12})?', row['value']):
            raise ValueError('Enter a positive decimal (24 integer and 12 fractional digits maximum).')
        event.value = Decimal(row['value'])
        if event.value <= 0:
            raise ValueError('Value must be positive.')
        if row['workflow'] == 'order':
            if row['unit'] != 'each' or event.value != event.value.to_integral_value():
                raise ValueError('Orders require whole units of each.')
        elif not re.fullmatch('[A-Z]{3}', row['unit']):
            raise ValueError('Use a three-letter uppercase currency.')
        if kind == 'expected':
            event.deadline = instant(row['deadline'])
            if event.deadline < event.time:
                raise ValueError('Deadline precedes expectation.')
    except ValueError as exc:
        event.error = str(exc)
    return event


def run(payload):
    cutoff = instant(payload['cutoff'])
    allocate = payload['allocate']
    if type(allocate) is not bool:
        raise ValueError('Choose a supported matching rule.')
    scopes = defaultdict(list)
    raw_rows = {}
    ids = Counter()
    for kind, fields in FIELDS.items():
        headers, records = parse(payload['inputs'][kind])
        mapping = payload['mapping'][kind]
        required = [f for f in fields if f != 'component' or allocate or mapping.get(f)]
        selected = [mapping.get(f) for f in required]
        if any(v not in headers for v in selected) or len(set(selected)) != len(selected):
            raise ValueError(f'Map each required {kind} field to a different column.')
        if not records and kind == 'expected':
            raise ValueError('The expectations file needs at least one row.')
        for line, original in records:
            row = {f: original[mapping[f]] for f in required}
            e = event_for(row, kind, line)
            if e.time is not None and e.time > cutoff:
                continue
            raw_rows[e.source] = original
            scopes[row['scope']].append(e)
            if kind == 'observed' and row.get('component','').strip():
                ids[row['scope'], row['workflow'], row['component']] += 1
    findings = []
    for scope, events in sorted(scopes.items()):
        by_source = {e.source:e for e in events}
        for f in investigate(events, cutoff):
            f.update(scope=scope, allocated=None, residual=None)
            group = [by_source[item['source']] for item in f['evidence']]
            if allocate:
                allocation(f, group, ids)
            elif f['status'] not in ('invalid','ambiguous') and any(
                ids[scope, f['workflow'], e.row.get('component')] > 1 for e in group
            ):
                f.update(status='duplicate', action=ACTIONS['duplicate'])
            for item in f['evidence']:
                item['original'] = raw_rows[item['source']]
            findings.append(f)
    return findings


def allocation(f, group, ids):
    targets = [e for e in group if e.row['kind'] == 'expected']
    obs = [e for e in group if e.row['kind'] == 'observed']
    if f['status'] == 'invalid' or len(targets) != 1 or not obs:
        return
    target, = targets
    if any(not e.row['component'].strip() for e in obs):
        status = 'ambiguous'
    elif any(ids[f['scope'], f['workflow'], e.row['component']] > 1 for e in obs):
        status = 'duplicate'
    elif any(e.row['unit'] != target.row['unit'] for e in obs):
        status = 'amount discrepancy'
    elif len({(e.time,e.value) for e in obs}) < len(obs):
        status = 'ambiguous'
    else:
        with localcontext() as ctx:
            ctx.prec = 48
            total = sum(e.value for e in obs)
            residual = target.value - total
        f.update(allocated=format(total,'f'), residual=format(residual,'f'))
        if residual > 0:
            status = 'partial'
        elif residual < 0:
            status = 'amount discrepancy' if f['workflow']=='invoice' else 'quantity mismatch'
        else:
            status = 'late' if max(e.time for e in obs) > target.deadline else 'clean'
    f['status'] = status
    f['action'] = 'Trace outstanding units with the carrier.' if status=='partial' and f['workflow']=='order' else ACTIONS[status]
