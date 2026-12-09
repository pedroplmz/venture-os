import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class Contract(unittest.TestCase):
    def test_confirmation_required_before_parsing(self):
        self.assertIsNotNone(importlib.util.find_spec('workspace_server'), 'P003 server missing')
        from workspace_server import dispatch
        for flag in (None, False, 1, 'true'):
            with self.assertRaisesRegex(ValueError, 'Confirm'):
                dispatch('/investigate', {'confirmed': flag})

    def test_unknown_route(self):
        from workspace_server import dispatch
        with self.assertRaises(KeyError):
            dispatch('/labels', {})

    def test_manual_override_evidence(self):
        from workspace_server import dispatch
        files = {p.stem: p.read_text() for p in (ROOT/'samples').glob('*.csv')}
        result = dispatch('/relationship', dict(files=files, role='payments', left='batch', right='batch'))
        self.assertEqual(result['cardinality'], 'many-to-many')
