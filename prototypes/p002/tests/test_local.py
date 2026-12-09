import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from investigation import preview, run

def sample():
    inputs = {k: (ROOT/'samples'/f'{k}.csv').read_text() for k in ('expected','observed')}
    return dict(inputs=inputs, mapping={k: {v:v for v in s.splitlines()[0].split(',')} for k,s in inputs.items()}, allocate=True, cutoff='2026-11-01T00:00Z')

class Local(unittest.TestCase):
    def test_split(self):
        rows = run(sample())
        self.assertCountEqual([r['status'] for r in rows], ['clean','partial','late','missing'])
        order = next(r for r in rows if r['workflow']=='order')
        self.assertEqual((order['allocated'],order['residual'],len(order['evidence'])), ('7','5',3))
    def test_replay(self):
        p=sample()
        p['inputs']['observed']=p['inputs']['observed'].replace('P-12','P-11')
        self.assertIn('duplicate',[r['status'] for r in run(p)])
    def test_invalid(self):
        p=sample()
        p['inputs']['observed']=p['inputs']['observed'].replace('64.50','NaN')
        self.assertIn('invalid',[r['status'] for r in run(p)])
    def test_strict(self):
        p=sample()
        p['allocate']=False
        self.assertEqual(sum(r['status']=='ambiguous' for r in run(p)),2)
    def test_cutoff(self):
        p=sample()
        p['cutoff']='2026-10-02T12:00Z'
        self.assertEqual([r['status'] for r in run(p)],['pending']*4)
    def test_mapping(self):
        p=sample()
        p['mapping']['expected']['key']='unknown'
        with self.assertRaises(ValueError): run(p)
    def test_csv(self):
        for s in ('a,a\n1,2','a,b\n1','a,b\n"broken'):
            with self.assertRaises(ValueError): preview(s)
    def test_reused_component_on_different_key(self):
        p=sample()
        p['inputs']['observed'] += 'North,invoice,INV-104,27,USD,2026-10-05T09:00Z,P-11\n'
        for allocation_rule in (True, False):
            p['allocate']=allocation_rule
            rows=run(p)
            self.assertEqual(next(r['status'] for r in rows if r['key']=='INV-104'),'duplicate')

    def test_mixed_unit_or_lookalike(self):
        p=sample()
        p['inputs']['observed']=p['inputs']['observed'].replace('35.50,USD','35.50,EUR')
        self.assertIn('amount discrepancy',[r['status'] for r in run(p)])
        p=sample()
        p['inputs']['observed']=p['inputs']['observed'].replace('35.50','64.50').replace('10-04T','10-03T')
        self.assertIn('ambiguous',[r['status'] for r in run(p)])
