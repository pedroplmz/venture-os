"""Bounded in-memory import and exact-key evidence for the confirmation screen."""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'p002'))
from investigation import parse  # Existing P002 byte, row, cell and CSV syntax limits.

REQUIRED = {
    'invoices': ('invoice_id', 'amount', 'currency'),
    'payments': ('payment_id', 'amount', 'currency'),
    'events': ('event_id',),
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


OPTIONAL = {
    'invoices': {'channel', 'payment_scope', 'invoice_time', 'amount_unit', 'timestamp'},
    'payments': {'payment_time', 'amount_unit', 'timestamp', 'invoice_ref'},
    'events': {'status', 'minutes', 'event_time', 'duration_unit', 'timestamp', 'invoice_ref'},
}
MEASURES.update({'payment_scope', 'invoice_time', 'payment_time', 'event_time', 'timestamp'})


def read_csv(raw):
    headers, records = parse(raw)
    if any(len(h) > 128 for h in headers):
        raise ValueError('Column names must be at most 128 characters.')
    return headers, records


def _mapping_fields(values, allowed, label):
    if not isinstance(values, dict):
        raise ValueError(f'{label} must be an object.')
    for name in values:
        if name not in allowed:
            raise ValueError(f'Unknown {label} field: {name}.')
    return values


def _mapped_headers(role, headers, selections):
    allowed = set(REQUIRED[role]) | OPTIONAL[role]
    _mapping_fields(selections, allowed, f'{role} column mapping')
    for name, original in selections.items():
        if not isinstance(original, str) or original not in headers:
            raise ValueError(f'Choose an existing column for {name}: {original!r}.')
    canonical = {original: name for name, original in selections.items()}
    if len(canonical) != len(selections):
        raise ValueError('Choose a different original column for each field.')
    names = [canonical.get(h, h) for h in headers]
    if len(set(names)) != len(names):
        raise ValueError('Column mapping collision with an existing header.')
    missing = [name for name in REQUIRED[role] if name not in names]
    if missing:
        raise ValueError('Missing columns: ' + ', '.join(missing))
    return names


def prepare_import(files, mapping):
    _mapping_fields(mapping, {'roles', 'columns'}, 'mapping')
    roles = {role: role for role in REQUIRED}
    roles.update(_mapping_fields(mapping.get('roles', {}), REQUIRED, 'roles'))
    columns = _mapping_fields(mapping.get('columns', {}), REQUIRED, 'columns')
    if any(not isinstance(source, str) or not source.strip() for source in roles.values()):
        raise ValueError('Map each role to a named source file.')
    if len(set(roles.values())) != len(roles):
        raise ValueError('Map each role to a different source file.')
    if not isinstance(files, dict):
        raise ValueError('Supply an object containing three CSV files.')
    for role, source in roles.items():
        if source not in files:
            raise ValueError(f'{role}: mapped file {source!r} is missing.')
    if len(files) != len(roles):
        raise ValueError('Supply exactly three mapped CSV files.')
    tables, source_mapping, originals = {}, {}, {}
    for role, source in roles.items():
        try:
            headers, records = read_csv(files[source])
            names = _mapped_headers(role, headers, columns.get(role, {}))
            if role == 'invoices' and not records:
                raise ValueError('Supply at least one invoice data row.')
        except ValueError as error:
            raise ValueError(f'{role}: {error}') from error
        original_names = dict(zip(names, headers))
        source_mapping[role] = dict(file=source, columns=original_names)
        originals.update((f'{role}:{line}', row) for line, row in records)
        tables[role] = names, [(line, {n: row[h] for n, h in original_names.items()})
                               for line, row in records]
    return tables, source_mapping, originals


def prepare(files):
    return prepare_import(files, {})[0]


def _distribution(records, column):
    # Preserve case and whitespace of nonempty keys, just as the engine does.
    return Counter(row[column] for _, row in records if row[column].strip())


def _metrics(column, counts, total):
    present = sum(counts.values())
    pattern = VALID_FORMAT.get(column)
    invalid = sum(n for value, n in counts.items() if not pattern.fullmatch(value)) if pattern else 0
    return dict(missing=total-present, invalid=invalid, distinct=len(counts),
                duplicate_rows=present-len(counts), coverage=present/total if total else 0)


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
                coverage=left_matches/left_rows, right_coverage=right_matches/right_rows if right_rows else 0,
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
