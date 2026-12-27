"""Schema check for research/demand/signals.jsonl (see .claude/agents/demand-miner.md)."""
import json
import re
import unittest
from pathlib import Path

SIGNALS = Path(__file__).resolve().parents[1] / "signals.jsonl"
FIELDS = {"id", "found", "published", "url", "origin_key", "kind", "stream", "who",
          "situation", "workaround", "cost", "strength", "tags"}
KINDS = {"pain", "request", "workaround", "payment", "market_move", "counter"}
STREAMS = {"patchferry", "last-playable", "adjacent"}
STRENGTHS = {"strong", "medium", "weak"}
ID = re.compile(r"DM-(\d{8})-\d{2,3}")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def load(text):
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip():
            rows.append((n, json.loads(line)))
    return rows


def problems(rows):
    out, seen = [], set()
    for n, r in rows:
        where = f"line {n}"
        missing = FIELDS - r.keys()
        if missing:
            out.append(f"{where}: missing {sorted(missing)}")
            continue
        m = ID.fullmatch(r["id"])
        if not m:
            out.append(f"{where}: bad id {r['id']!r}")
        elif m.group(1) != r["found"].replace("-", ""):
            out.append(f"{where}: id date does not match found")
        if r["id"] in seen:
            out.append(f"{where}: duplicate id {r['id']}")
        seen.add(r["id"])
        if not DATE.fullmatch(r["found"]):
            out.append(f"{where}: bad found date")
        if r["published"] != "unknown" and not DATE.fullmatch(r["published"]):
            out.append(f"{where}: bad published date")
        if not r["url"].startswith("https://"):
            out.append(f"{where}: url must be https")
        if r["kind"] not in KINDS:
            out.append(f"{where}: bad kind {r['kind']!r}")
        if r["stream"] not in STREAMS:
            out.append(f"{where}: bad stream {r['stream']!r}")
        if r["strength"] not in STRENGTHS:
            out.append(f"{where}: bad strength {r['strength']!r}")
        if not isinstance(r["tags"], list):
            out.append(f"{where}: tags must be a list")
        if len(r["situation"].split()) > 40:
            out.append(f"{where}: situation over 40 words")
        if "supersedes" in r and r["supersedes"] not in seen:
            out.append(f"{where}: supersedes unknown or later id")
        text = " ".join(str(r[k]) for k in ("who", "situation", "workaround", "cost"))
        if EMAIL.search(text):
            out.append(f"{where}: looks like an email address (no personal data)")
    return out


GOOD = {"id": "DM-20261219-01", "found": "2026-12-19", "published": "unknown",
        "url": "https://example.org/x", "origin_key": "web:example.org/x", "kind": "pain",
        "stream": "patchferry", "who": "solo dev", "situation": "lost work",
        "workaround": "unknown", "cost": "unknown", "strength": "weak", "tags": []}


class SignalsFile(unittest.TestCase):
    def test_file_is_valid(self):
        rows = load(SIGNALS.read_text(encoding="utf-8")) if SIGNALS.exists() else []
        self.assertEqual(problems(rows), [])


class Checker(unittest.TestCase):
    def test_accepts_good_row(self):
        self.assertEqual(problems([(1, GOOD)]), [])

    def test_rejects_duplicate_id(self):
        self.assertTrue(any("duplicate" in p for p in problems([(1, GOOD), (2, GOOD)])))

    def test_rejects_missing_field(self):
        row = {k: v for k, v in GOOD.items() if k != "origin_key"}
        self.assertTrue(problems([(1, row)]))

    def test_rejects_bad_kind_and_http(self):
        row = dict(GOOD, kind="idea", url="http://example.org")
        found = problems([(1, row)])
        self.assertEqual(len(found), 2)

    def test_rejects_email(self):
        row = dict(GOOD, who="dev at someone@example.com")
        self.assertTrue(any("email" in p for p in problems([(1, row)])))

    def test_rejects_id_date_mismatch(self):
        row = dict(GOOD, found="2026-12-20")
        self.assertTrue(any("id date" in p for p in problems([(1, row)])))


if __name__ == "__main__":
    unittest.main()
