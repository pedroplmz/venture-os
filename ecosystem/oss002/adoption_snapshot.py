"""Record one dated, read-only adoption snapshot for a public repository.

Every metric is kept separate, with its source, window and a status:
  measured     the source answered and the value is what it returned (0 is a real zero)
  lower_bound  the source answered but can only see part of the population
  unknown      no source could be read; value is null, never 0

External means a GitHub login outside --internal and not a bot. Venture's own
stars, clones, installs and agent runs are QA, never adoption.

The collector only issues GET requests: GitHub through the authenticated `gh`
CLI and PyPI through its public JSON API. Standard library only.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import statistics
import subprocess
import urllib.error
import urllib.parse
import urllib.request

REPO = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+")


class Unavailable(Exception):
    pass


def gh(path):
    """GET one GitHub REST path (pages concatenated when the result is a list)."""
    items, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        url = f"{path}{sep}per_page=100&page={page}"
        done = subprocess.run(["gh", "api", "--method", "GET", url], capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise Unavailable((done.stderr or done.stdout).strip().splitlines()[-1][:200])
        data = json.loads(done.stdout or "null")
        if not isinstance(data, list):
            return data
        items += data
        if len(data) < 100 or page >= 20:
            return items
        page += 1


def pypi(name):
    try:
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/json", timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise Unavailable(f"pypi.org HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise Unavailable(f"pypi.org unreachable: {exc}") from None


def is_external(login, internal):
    return bool(login) and login.lower() not in internal and not login.lower().endswith("[bot]")


def parse_time(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


class Snapshot:
    def __init__(self, repo, captured):
        self.repo, self.captured, self.metrics = repo, captured, []

    def add(self, metric, track, fn, source, window):
        row = {"id": metric, "track": track, "source": source, "window": window}
        try:
            value, status, note = fn()
            row.update(value=value, status=status, note=note)
        except Unavailable as exc:
            row.update(value=None, status="unknown", note=str(exc))
        self.metrics.append(row)


def collect(repo, internal, package, captured, api=gh, registry=pypi):
    s = Snapshot(repo, captured)
    year_ago = captured - timedelta(days=365)
    cache = {}

    def get(path):
        if path not in cache:
            cache[path] = api(path)
        return cache[path]

    def split(logins):
        ext = sorted({l for l in logins if is_external(l, internal)})
        return len(ext), "measured", f"external: {ext}; internal or bot excluded: {len(logins) - len(ext)}"

    def pypi_published():
        data = registry(package)
        if data is None:
            return False, "measured", f"pypi.org/pypi/{package}/json returned 404"
        return True, "measured", f"latest {data['info']['version']}"

    s.add("pypi_published", "A", pypi_published, f"https://pypi.org/pypi/{package}/json", "at capture")

    def downloads():
        if registry(package) is None:
            return None, "unknown", "not on PyPI; there are no registry downloads to measure"
        raise Unavailable("pypistats/BigQuery not reachable from this collector; record from a maintainer machine")

    s.add("pypi_downloads_last_month", "A", downloads, "pypistats.org or BigQuery pypi.file_downloads",
          "previous full UTC calendar month")
    s.add("dependent_repos", "A'", lambda: (_ for _ in ()).throw(Unavailable(
          "GitHub has no REST endpoint for dependents; read the dependency graph page by hand")),
          f"https://github.com/{repo}/network/dependents", "at capture")
    s.add("stars_external", "F", lambda: split([u["login"] for u in get(f"repos/{repo}/stargazers")]),
          f"GET repos/{repo}/stargazers", "all time")
    s.add("forks_external", "F", lambda: split([f["owner"]["login"] for f in get(f"repos/{repo}/forks")]),
          f"GET repos/{repo}/forks", "all time")

    def traffic(kind):
        def fn():
            data = get(f"repos/{repo}/traffic/{kind}")
            return ({"count": data["count"], "uniques": data["uniques"]}, "measured",
                    "includes Venture's own visits and clones; GitHub does not identify visitors")
        return fn

    s.add("views_14d", "F", traffic("views"), f"GET repos/{repo}/traffic/views", "GitHub trailing 14 days")
    s.add("clones_14d", "F", traffic("clones"), f"GET repos/{repo}/traffic/clones", "GitHub trailing 14 days")
    s.add("referrers_14d", "F", lambda: ([{"referrer": r["referrer"], "uniques": r["uniques"]}
          for r in get(f"repos/{repo}/traffic/popular/referrers")], "measured", ""),
          f"GET repos/{repo}/traffic/popular/referrers", "GitHub trailing 14 days")

    def pulls():
        return get(f"repos/{repo}/pulls?state=all")

    def merged_contributors():
        logins = [p["user"]["login"] for p in pulls() if p.get("merged_at")
                  and parse_time(p["merged_at"]) >= year_ago]
        return split(logins)

    s.add("external_contributors_merged_12m", "D", merged_contributors,
          f"GET repos/{repo}/pulls?state=all (merged_at)", "trailing 365 days")

    def outside_threads():
        issues = get(f"repos/{repo}/issues?state=all")
        return split([i["user"]["login"] for i in issues])

    s.add("external_issue_or_pr_authors", "D", outside_threads, f"GET repos/{repo}/issues?state=all",
          "all time")

    def first_response():
        waits = []
        for item in get(f"repos/{repo}/issues?state=all"):
            author = item["user"]["login"]
            if not is_external(author, internal):
                continue
            replies = [c for c in get(f"repos/{repo}/issues/{item['number']}/comments")
                       if c["user"]["login"] != author]
            if replies:
                waits.append((parse_time(replies[0]["created_at"]) - parse_time(item["created_at"])).total_seconds() / 3600)
        if not waits:
            return None, "unknown", "no external issue or PR has a reply yet"
        return round(statistics.median(waits), 1), "measured", f"hours, over {len(waits)} external threads"

    s.add("median_first_response_hours", "D", first_response, f"GET repos/{repo}/issues/*/comments", "all time")

    def releases():
        rel = get(f"repos/{repo}/releases")
        return ([{"tag": r["tag_name"], "published_at": r["published_at"]} for r in rel if not r["draft"]],
                "measured", "")

    s.add("releases", "E", releases, f"GET repos/{repo}/releases", "all time")
    return s


def track_c(login, captured, api=gh):
    """Maintainer's merged PRs in repos they do not own (Track C). Search sees only what the token can."""
    since = (captured - timedelta(days=365)).date().isoformat()
    q = f"is:pr is:merged author:{login} -user:{login} merged:>={since}"
    try:
        data = api(f"search/issues?q={urllib.parse.quote(q)}")
        total = data["total_count"] if isinstance(data, dict) else None
        return {"id": "maintainer_merged_prs_elsewhere_12m", "track": "C", "value": total,
                "status": "lower_bound", "source": f"GET search/issues q={q}", "window": "trailing 365 days",
                "note": "search only covers repositories this token can see; confirm on github.com"}
    except Unavailable as exc:
        return {"id": "maintainer_merged_prs_elsewhere_12m", "track": "C", "value": None, "status": "unknown",
                "source": f"GET search/issues q={q}", "window": "trailing 365 days", "note": str(exc)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", help="owner/name")
    p.add_argument("--package", help="PyPI project name (default: repo name)")
    p.add_argument("--internal", action="append", default=[],
                   help="login counted as Venture, not external (repeatable; the repo owner is always internal)")
    p.add_argument("--maintainer", help="login to measure Track C for")
    p.add_argument("--out", type=Path, help="write here instead of stdout; refuses to overwrite")
    a = p.parse_args(argv)
    if not REPO.fullmatch(a.repo):
        p.error("repo must be owner/name")
    captured = datetime.now(timezone.utc).replace(microsecond=0)
    internal = {a.repo.split("/")[0].lower(), *(x.lower() for x in a.internal)}
    snap = collect(a.repo, internal, a.package or a.repo.split("/")[1], captured)
    metrics = snap.metrics + ([track_c(a.maintainer, captured)] if a.maintainer else [])
    doc = {"schema": 1, "repository": a.repo, "captured_at": captured.isoformat(),
           "internal_logins": sorted(internal), "metrics": metrics}
    text = json.dumps(doc, indent=2, sort_keys=False) + "\n"
    if a.out:
        with open(a.out, "x", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
