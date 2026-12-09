import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from package_app import build


class PackageTests(unittest.TestCase):
    def test_archive_contains_runtime_and_dev_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "app.zip"
            build(dest)
            with ZipFile(dest) as bundle:
                names = bundle.namelist()
                self.assertIn("prototypes/p003/dev/request.json", names)
                self.assertIn("prototypes/p003/workspace_server.py", names)
                self.assertFalse(any("/evaluation/" in name for name in names))
