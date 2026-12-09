import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from profile_data import prepare, profile, relationship


FILES = {
    'invoices': 'invoice_id,account,channel,amount,currency\nA,X,web,10,USD\nB,X,web,bad,USD\nC,,manual,,US\n',
    'payments': 'payment_id,ref,group,amount,currency\nP,A,X,8,USD\nQ,A,X,2,USD\nR,B,Y,10,EUR\nS,Z,,10,EUR\n',
    'events': 'event_id,order,status,minutes\nE,A,review,15\nF,D,ok,ten\n'
}


class ProfileTests(unittest.TestCase):
    def test_rows_and_original_values_preserved(self):
        tables = prepare(FILES)
        self.assertEqual(tables['invoices'][1][1][0], 3)
        self.assertEqual(tables['invoices'][1][1][1]['amount'], 'bad')
        p = profile(tables)['profiles']
        self.assertEqual(p['invoices']['rows'], 3)
        columns = p['invoices']['columns']
        self.assertEqual(columns['amount']['invalid'], 1)
        self.assertEqual(columns['amount']['missing'], 1)
        self.assertEqual(columns['currency']['invalid'], 1)
        self.assertEqual(columns['account']['distinct'], 1)
        self.assertEqual(columns['account']['duplicate_rows'], 1)
        self.assertAlmostEqual(columns['account']['coverage'], 2/3)
        self.assertEqual(p['events']['columns']['minutes']['invalid'], 1)

    def test_candidates_expose_overlap_and_many_to_many_expansion(self):
        picks = profile(prepare(FILES))['suggestions']['payments']
        best = picks[0]
        self.assertEqual((best['left'], best['right']), ('invoice_id', 'ref'))
        self.assertEqual(best['matched_keys'], 2)
        self.assertAlmostEqual(best['coverage'], 2/3)
        self.assertAlmostEqual(best['right_coverage'], 3/4)
        many = next(p for p in picks if (p['left'],p['right']) == ('account','group'))
        self.assertEqual(many['cardinality'], 'many-to-many')
        self.assertTrue(many['risk'])
        self.assertEqual(many['join_rows'], 4)

    def test_refuses_bad_tables_and_reports_role(self):
        for table in ('amount,currency,channel\n', 'x,y\n1,2\n',
                      'x,x\n1,2\n', 'amount,currency,channel\n10,USD\n'):
            with self.subTest(table=table), self.assertRaisesRegex(ValueError, 'invoices'):
                prepare(dict(FILES, invoices=table))
        with self.assertRaises(ValueError):
            prepare(dict(FILES, labels='outcome\ntrue\n'))

    def test_no_overlap_returns_no_candidate(self):
        files = dict(FILES, events='event_id,order,status,minutes\nE,Z,ok,1\n')
        self.assertEqual(profile(prepare(files))['suggestions']['events'], [])

    def test_units_are_profiled_on_import(self):
        invoices = 'invoice_id,channel,amount,currency,amount_unit\nA,retail,123,USD,cents\n'
        events = 'event_id,id,status,minutes,duration_unit\nE,A,ok,3,hours\n'
        result = profile(prepare(dict(FILES, invoices=invoices, events=events)))
        for role, column in [('invoices', 'amount_unit'), ('events', 'duration_unit')]:
            self.assertEqual(result['profiles'][role]['columns'][column]['invalid'], 1)

    def test_manual_comparison_exposes_zero_coverage(self):
        pair = relationship(prepare(FILES), 'events', 'channel', 'minutes')
        self.assertEqual(pair['coverage'], 0)
        self.assertEqual(pair['join_rows'], 0)
        self.assertEqual(pair['cardinality'], 'no overlap')

    def test_invoices_require_stable_entity_identifier(self):
        files = dict(FILES, invoices='amount,currency,channel,ref\n10,EUR,retail,R1\n')
        with self.assertRaisesRegex(ValueError, 'invoice_id'):
            prepare(files)
