"""Bounded in-memory import and exact-key evidence for the confirmation screen."""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'p002'))
from investigation import parse  # Existing P002 byte, row, cell and CSV syntax limits.

REQUIRED = {
    'invoices': ('invoice_id', 'amount', 'currency', 'channel'),
    'payments': ('payment_id', 'amount', 'currency'),
    'events': ('event_id', 'status', 'minutes'),
}
MEASURES = {'amount', 'currency', 'channel', 'status', 'minutes', 'duration_unit', 'amount_unit'}
DECIMAL = re.compile(r'[0-9]{1,16}(?:\.[0-9]{1,6})?')
VALID_FORMAT = {
    'amount': DECIMAL,
    'minutes': DECIMAL,
    'currency': re.compile('[A-Z]{3}'),
    'duration_unit': re.compile('minutes'),
    'amount_unit': re.compile('major'),
}


def prepare(files):
    if not isinstance(files, dict) or files.keys() != REQUIRED.keys():
        raise ValueError('Supply exactly the invoices, payments and events CSV files.')
    tables = {}
    for role, required in REQUIRED.items():
        try:
            headers, records = parse(files[role])
            if any(len(h) > 128 for h in headers):
                raise ValueError('Column names must be at most 128 characters.')
            missing = [h for h in required if h not in headers]
            if missing:
                raise ValueError('Missing columns: ' + ', '.join(missing))
            if not records:
                raise ValueError('Supply at least one data row.')
        except ValueError as error:
            raise ValueError(f'{role}: {error}') from error
        tables[role] = headers, records
    return tables


def _distribution(records, column):
    # Preserve case and whitespace of nonempty keys, just as the engine does.
    return Counter(row[column] for _, row in records if row[column].strip())


def _metrics(column, counts, total):
    present = sum(counts.values())
    pattern = VALID_FORMAT.get(column)
    invalid = sum(n for value, n in counts.items() if not pattern.fullmatch(value)) if pattern else 0
    return dict(missing=total-present, invalid=invalid, distinct=len(counts),
                duplicate_rows=present-len(counts), coverage=present/total)


def _pair(left, right, lc, rc, left_rows, right_rows):
    shared = lc.keys() & rc.keys()
    left_matches = sum(lc[k] for k in shared)
    right_matches = sum(rc[k] for k in shared)
    left_many = left_matches > len(shared)
    right_many = right_matches > len(shared)
    if not shared:
        cardinality, risk = 'no overlap', 'No shared nonblank values.'
    elif left_many and right_many:
        cardinality, risk = 'many-to-many', 'Repeated keys on both sides can multiply rows.'
    elif left_many:
        cardinality, risk = 'many-to-one', 'Repeated invoice keys prevent unique attribution.'
    elif right_many:
        cardinality, risk = 'one-to-many', 'Inspect repeated downstream rows for replays or valid installments.'
    else:
        cardinality, risk = 'one-to-one', 'Unique shared values alone do not establish identity.'
    return dict(left=left, right=right, matched_keys=len(shared),
                matched_left=left_matches, matched_right=right_matches,
                coverage=left_matches/left_rows, right_coverage=right_matches/right_rows,
                join_rows=sum(lc[k]*rc[k] for k in shared), cardinality=cardinality, risk=risk)


def relationship(tables, role, left, right):
    """Evidence for any manually selected pair, including unsupported overlaps."""
    if role not in ('payments', 'events') or left not in tables['invoices'][0] or right not in tables[role][0]:
        raise ValueError('Select a column in each dataset.')
    invoices, downstream = tables['invoices'][1], tables[role][1]
    return _pair(left, right, _distribution(invoices, left), _distribution(downstream, right),
                 len(invoices), len(downstream))


def _rank(pair):
    # Favor broad two-sided coverage with distinguishing values on each side.
    specificity = pair['matched_keys'] / max(pair['matched_left'], pair['matched_right'])
    return (-min(pair['coverage'], pair['right_coverage']) * specificity,
            -pair['matched_keys'], pair['left'], pair['right'])


def profile(tables):
    profiles, counts, suggestions = {}, {}, {}
    for role, (headers, records) in tables.items():
        counts[role] = {col: _distribution(records, col) for col in headers}
        columns = {col: _metrics(col, frequencies, len(records))
                   for col, frequencies in counts[role].items()}
        profiles[role] = dict(headers=headers, rows=len(records), columns=columns)
    for role in ('payments', 'events'):
        pairs = []
        for left, lc in counts['invoices'].items():
            for right, rc in counts[role].items():
                if left in MEASURES or right in MEASURES:
                    continue
                pair = _pair(left, right, lc, rc, profiles['invoices']['rows'], profiles[role]['rows'])
                if pair['matched_keys']:
                    pairs.append(pair)
        suggestions[role] = sorted(pairs, key=_rank)[:12]
    return dict(profiles=profiles, suggestions=suggestions)
