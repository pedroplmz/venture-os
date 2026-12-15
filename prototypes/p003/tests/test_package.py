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

    def test_extracted_windows_launcher_starts_on_a_free_loopback_port(self):
        import os
        import subprocess
        with tempfile.TemporaryDirectory(prefix="Ledgerdesk test ") as temp:
            dest = Path(temp) / "app.zip"
            build(dest)
            with ZipFile(dest) as bundle:
                self.assertIn("Open Ledgerdesk.cmd", bundle.namelist())
                bundle.extractall(temp)
            if os.name != "nt":
                self.skipTest("Windows command launcher")
            # Launch from another directory. Avoid opening a browser during tests.
            launcher = Path(temp) / "Open Ledgerdesk.cmd"
            with subprocess.Popen(
                ["cmd.exe", "/d", "/c", str(launcher), "--check"],
                cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True,
            ) as proc:
                output = proc.communicate(timeout=15)[0]
                self.assertEqual(proc.returncode, 0, output)
                self.assertRegex(output, r"Ready http://127[.]0[.]0[.]1:[0-9]+/")
