import csv
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


def instant(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.utcoffset() is None:
        raise ValueError('timestamp needs timezone')
    return parsed


@dataclass
class Event:
    row: dict
    source: str
    time: datetime = None
    deadline: datetime = None
    value: Decimal = None
    error: str = ''


def load(path):
    fields = 'workflow key kind value unit time deadline'.split()
    with path.open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != fields:
            raise ValueError('Expected header: ' + ','.join(fields))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'Wrong column count at line {reader.line_num}')
            event = Event(row, f'{path.name}:{reader.line_num}')
            try:
                event.time = instant(row['time'])
                if row['workflow'] not in ('invoice', 'order') or row['kind'] not in ('expected', 'observed'):
                    raise ValueError('Unknown workflow or event kind')
                if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', row['value']):
                    raise ValueError('Invalid unsigned decimal')
                event.value = Decimal(row['value'])
                if event.value <= 0:
                    raise ValueError('Expected a positive value')
                if row['workflow'] == 'order':
                    if row['unit'] != 'each' or event.value != event.value.to_integral_value():
                        raise ValueError('Expected whole units of each')
                elif not re.fullmatch('[A-Z]{3}', row['unit']):
                    raise ValueError('Expected three-letter currency')
                if row['kind'] == 'expected':
                    event.deadline = instant(row['deadline'])
                    if event.deadline < event.time:
                        raise ValueError('Deadline precedes expectation')
                elif row['deadline']:
                    raise ValueError('Unexpected deadline on observation')
            except ValueError as exc:
                event.error = str(exc)
            yield event
