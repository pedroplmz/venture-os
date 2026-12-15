import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workspace_server import dispatch

FILES = {
    'billing': 'Document,Charge,ISO,Coverage\nA,14,USD,complete\n',
    'cash': 'Entry,Document,Net,ISO\nP,A,10,USD\n',
    'log': 'Record,Document\nE,A\n',
}
ROLES = {'invoices': 'billing', 'payments': 'cash', 'events': 'log'}
COLUMNS = {
    'invoices': {'invoice_id': 'Document', 'amount': 'Charge', 'currency': 'ISO', 'payment_scope': 'Coverage'},
    'payments': {'payment_id': 'Entry', 'amount': 'Net', 'currency': 'ISO'},
    'events': {'event_id': 'Record'},
}
KEYS = {r: ['invoice_id', 'Document'] for r in ('payments', 'events')}


class MappingTests(unittest.TestCase):
    def test_profile_and_investigate_use_confirmed_mapping_and_original_evidence(self):
        request = dict(files=FILES, mapping=dict(roles=ROLES, columns=COLUMNS))
        try:
            profile = dispatch('/profile', request)
        except ValueError as err:
            self.fail(f'Mapped files should profile: {err}')
        self.assertIn('invoice_id', profile['profiles']['invoices']['headers'])
        self.assertEqual(profile['source_mapping']['payments']['file'], 'cash')
        self.assertEqual(profile['source_mapping']['invoices']['columns']['invoice_id'], 'Document')
        with self.assertRaisesRegex(ValueError, 'Confirm'):
            dispatch('/investigate', dict(request, keys=KEYS))
        result = dispatch('/investigate', dict(request, keys=KEYS, confirmed=True))
        self.assertEqual(result['source_records']['invoices:2']['Document'], 'A')
        self.assertNotIn('invoice_id', result['source_records']['invoices:2'])
        self.assertEqual(result['source_mapping'], profile['source_mapping'])

    def test_empty_downstream_extract_has_zero_coverage(self):
        request = dict(files=dict(FILES, cash=FILES['cash'].splitlines()[0]),
                       mapping=dict(roles=ROLES, columns=COLUMNS))
        try:
            pair = dispatch('/relationship', dict(request, role='payments', left='invoice_id', right='Document'))
        except ValueError as err:
            self.fail(f'Header-only payment extract should profile: {err}')
        self.assertEqual(pair['right_coverage'], 0)

    def test_rejects_invalid_mapping_with_actionable_error(self):
        for mapping, reason in [
            ([], 'mapping'), ({'other': {}}, 'other'), ({'roles': []}, 'roles'),
            ({'roles': dict(ROLES, invoices='cash')}, 'different'),
            ({'roles': dict(ROLES, invoices='absent')}, 'absent'),
            ({'roles': ROLES, 'columns': {'other': {}}}, 'other'),
            ({'roles': ROLES, 'columns': {'invoices': []}}, 'invoices'),
            ({'roles': ROLES, 'columns': {'invoices': {'bogus': 'ISO'}}}, 'bogus'),
            ({'roles': ROLES, 'columns': {'invoices': {'currency': 'missing'}}}, 'missing'),
            ({'roles': ROLES, 'columns': {'invoices': {'amount': 'ISO', 'currency': 'ISO'}}}, 'different'),
        ]:
            with self.subTest(mapping=mapping), self.assertRaisesRegex(ValueError, reason):
                dispatch('/profile', dict(files=FILES, mapping=mapping))

    def test_rejects_overwriting_an_existing_header(self):
        files = dict(FILES, billing=FILES['billing'].replace('Document,', 'invoice_id,Document,').replace('A,', 'X,A,'))
        with self.assertRaisesRegex(ValueError, 'collision'):
            dispatch('/profile', dict(files=files, mapping=dict(roles=ROLES, columns=COLUMNS)))

    def test_raw_header_preview_uses_bounded_parser(self):
        try:
            result = dispatch('/headers', {'csv': FILES['cash']})
        except KeyError as err:
            self.fail(f'Missing header preview: {err}')
        self.assertEqual(result, {'headers': ['Entry', 'Document', 'Net', 'ISO']})
        with self.assertRaisesRegex(ValueError, 'unique'):
            dispatch('/headers', {'csv': 'a,a\n1,2\n'})
