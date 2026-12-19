import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "ledger.py"


def entry(**overrides):
    base = {
        "id": "PF002-P0",
        "title": "Reproduce and fix the Linux filter regression",
        "issue": 30,
        "repo": "pedroplmz/patchferry",
        "owner": "Claude Code",
        "status": "active",
        "branch": "fix/pf002-filter",
        "base": "0add752c972b35275048b1eba7634d01eda2a530",
        "scope": ["relay.py", "test_hardening.py"],
        "acceptance": ["exact failing case reproduced or ruled out with raw output"],
        "next_action": "Run the suite on Git 2.43.0 / Python 3.12.3",
        "blockers": [],
        "evidence": [],
        "updated": "2026-12-15T15:00:00Z",
    }
    base.update(overrides)
    return base


class LedgerCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def put(self, data, name=None):
        name = name or f"{data['id']}.json"
        (self.dir / name).write_text(json.dumps(data))

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(CLI), *args, "--dir", str(self.dir)],
                              capture_output=True, text=True)

    def assert_rejects(self, needle):
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(needle, result.stderr)

    def test_valid_ledger_passes(self):
        self.put(entry())
        self.put(entry(id="LD-REVIEW", repo="pedroplmz/venture-os", owner="Codex",
                       branch="local/ld-report", scope=["prototypes/p003/"], issue=None))
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 assignments", result.stdout)

    def test_missing_and_unknown_fields_rejected(self):
        data = entry()
        del data["next_action"]
        self.put(data)
        self.assert_rejects("fields")
        self.put(dict(entry(), extra=1))
        self.assert_rejects("fields")

    def test_file_name_must_match_id(self):
        self.put(entry(), name="other.json")
        self.assert_rejects("file name")

    def test_unknown_owner_and_status_rejected(self):
        self.put(entry(owner="Grokk"))
        self.assert_rejects("owner")
        self.put(entry(status="doing"))
        self.assert_rejects("status")

    def test_active_work_needs_owner_branch_base_and_next_action(self):
        for field, value in (("owner", "unassigned"), ("branch", None), ("base", None),
                             ("next_action", "")):
            with self.subTest(field=field):
                self.put(entry(**{field: value}))
                self.assert_rejects("active")

    def test_invalid_revision_rejected(self):
        self.put(entry(base="0add752"))
        self.assert_rejects("revision")

    def test_unsafe_scope_rejected(self):
        for scope in (["../secret"], ["/etc"], [""], []):
            with self.subTest(scope=scope):
                self.put(entry(scope=scope))
                self.assert_rejects("scope")

    def test_overlapping_active_scopes_in_same_repo_are_writer_conflicts(self):
        self.put(entry())
        self.put(entry(id="PF002-P1", owner="Codex", branch="release/v0.2", scope=["relay.py"]))
        self.assert_rejects("writer conflict")

    def test_directory_scope_overlaps_files_beneath_it(self):
        self.put(entry(scope=["prototypes/p003/"], repo="pedroplmz/venture-os"))
        self.put(entry(id="LD-2", repo="pedroplmz/venture-os", owner="Codex", branch="x",
                       scope=["prototypes/p003/web/app.js"]))
        self.assert_rejects("writer conflict")

    def test_same_branch_for_two_active_assignments_is_conflict(self):
        self.put(entry())
        self.put(entry(id="PF002-DOCS", scope=["README.md"]))
        self.assert_rejects("writer conflict")

    def test_disjoint_or_inactive_scopes_do_not_conflict(self):
        self.put(entry())
        self.put(entry(id="PF002-CI", owner="Codex", branch="ci/matrix", scope=[".github/"]))
        self.put(entry(id="OLD", status="archived", owner="unassigned", branch=None,
                       base=None, scope=["relay.py"]))
        self.put(entry(id="OTHER-REPO", repo="pedroplmz/venture-os", owner="Dot",
                       branch="ops/x", scope=["relay.py"]))
        result = self.run_cli("check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_duplicate_keys_and_bad_json_rejected(self):
        (self.dir / "PF002-P0.json").write_text('{"id": "PF002-P0", "id": "x"}')
        self.assert_rejects("duplicate")
        (self.dir / "PF002-P0.json").write_text("{")
        self.assert_rejects("JSON")

    def test_evidence_items_need_date_claim_and_source(self):
        self.put(entry(evidence=[{"date": "2026-12-15", "claim": "20/20 pass"}]))
        self.assert_rejects("evidence")

    def test_board_groups_by_status_and_shows_next_action(self):
        self.put(entry())
        self.put(entry(id="Q1", status="queued", owner="unassigned", branch=None, base=None,
                       next_action="Wait for P0", scope=["pyproject.toml"]))
        result = self.run_cli("board")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertLess(out.index("## active"), out.index("## queued"))
        self.assertIn("Run the suite on Git 2.43.0", out)
        self.assertIn("| Q1 |", out)

    def test_board_shows_focus_allocation_and_targets_first(self):
        self.put(entry())
        focus = self.dir.parent / "focus.json"
        focus.write_text(json.dumps({"period": {"start": "2026-12-19", "end": "2027-01-18"},
                                     "thesis": "Reliability lab", "decision": "ops/D.md",
                                     "allocation": [{"stream": "PatchFerry", "share": 55, "focus": "core"}],
                                     "targets": [{"metric": "Verified external users", "target": 10,
                                                  "current": "unknown"}],
                                     "not_progress": "Commits are inputs"}))
        out = self.run_cli("board", "--focus", str(focus)).stdout
        self.assertLess(out.index("## Focus 2026-12-19 to 2027-01-18"), out.index("## active"))
        self.assertIn("| PatchFerry | 55% | core |", out)
        self.assertIn("| Verified external users | 10 | unknown |", out)
        self.assertIn("**Not progress:** Commits are inputs", out)

    def test_board_without_focus_file_still_works(self):
        self.put(entry())
        result = self.run_cli("board", "--focus", str(self.dir / "missing.json"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("## Focus", result.stdout)

    def test_board_refuses_invalid_ledger(self):
        self.put(entry(status="doing"))
        self.assertEqual(self.run_cli("board").returncode, 1)


if __name__ == "__main__":
    unittest.main()
