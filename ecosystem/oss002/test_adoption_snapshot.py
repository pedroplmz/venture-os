import unittest
from datetime import datetime, timezone

import adoption_snapshot as a

NOW = datetime(2026, 12, 15, tzinfo=timezone.utc)


def fake(routes):
    def api(path):
        for prefix, value in routes.items():
            if path.startswith(prefix):
                if isinstance(value, Exception):
                    raise value
                return value
        raise a.Unavailable(f"no route {path}")
    return api


def by_id(snap):
    return {m["id"]: m for m in snap.metrics}


BASE = {
    "repos/o/r/stargazers": [{"login": "o"}, {"login": "Stranger"}, {"login": "dependabot[bot]"}],
    "repos/o/r/forks": [],
    "repos/o/r/traffic/views": {"count": 3, "uniques": 1},
    "repos/o/r/traffic/clones": {"count": 0, "uniques": 0},
    "repos/o/r/traffic/popular/referrers": [],
    "repos/o/r/pulls": [
        {"user": {"login": "stranger"}, "merged_at": "2026-11-01T00:00:00Z"},
        {"user": {"login": "stranger"}, "merged_at": "2026-11-02T00:00:00Z"},
        {"user": {"login": "old"}, "merged_at": "2025-01-01T00:00:00Z"},
        {"user": {"login": "o"}, "merged_at": "2026-11-03T00:00:00Z"},
        {"user": {"login": "closed"}, "merged_at": None},
    ],
    "repos/o/r/issues/7/comments": [{"user": {"login": "o"}, "created_at": "2026-12-01T06:00:00Z"}],
    "repos/o/r/issues": [{"number": 7, "user": {"login": "stranger"}, "created_at": "2026-12-01T00:00:00Z"}],
    "repos/o/r/releases": [{"tag_name": "v1", "published_at": "x", "draft": False},
                           {"tag_name": "v2", "published_at": None, "draft": True}],
}


class Collect(unittest.TestCase):
    def run_with(self, routes, registry=lambda name: None):
        return by_id(a.collect("o/r", {"o"}, "r", NOW, api=fake(routes), registry=registry))

    def test_external_counts_exclude_owner_bots_and_case(self):
        m = self.run_with(BASE)
        self.assertEqual(m["stars_external"]["value"], 1)
        self.assertEqual(m["external_contributors_merged_12m"]["value"], 1)   # deduplicated, 12-month window
        self.assertEqual(m["median_first_response_hours"]["value"], 6.0)
        self.assertEqual([r["tag"] for r in m["releases"]["value"]], ["v1"])

    def test_unreadable_source_is_unknown_not_zero(self):
        m = self.run_with(dict(BASE, **{"repos/o/r/traffic/views": a.Unavailable("HTTP 403")}))
        self.assertIsNone(m["views_14d"]["value"])
        self.assertEqual(m["views_14d"]["status"], "unknown")
        self.assertEqual(m["clones_14d"]["status"], "measured")

    def test_unpublished_package_has_no_download_count(self):
        m = self.run_with(BASE)
        self.assertIs(m["pypi_published"]["value"], False)
        self.assertIsNone(m["pypi_downloads_last_month"]["value"])
        self.assertEqual(m["dependent_repos"]["status"], "unknown")

    def test_published_package_downloads_stay_unknown_here(self):
        m = self.run_with(BASE, registry=lambda name: {"info": {"version": "0.2.0"}})
        self.assertIs(m["pypi_published"]["value"], True)
        self.assertEqual(m["pypi_downloads_last_month"]["status"], "unknown")

    def test_track_c_is_a_lower_bound(self):
        row = a.track_c("o", NOW, api=fake({"search/issues": {"total_count": 4}}))
        self.assertEqual((row["value"], row["status"]), (4, "lower_bound"))
        row = a.track_c("o", NOW, api=fake({}))
        self.assertEqual((row["value"], row["status"]), (None, "unknown"))


if __name__ == "__main__":
    unittest.main()
