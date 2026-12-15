"""Save an authenticated GitHub traffic export; this program never calls GitHub."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re


def metric(payload, key, captured):
    if not isinstance(payload, dict) or not isinstance(payload.get(key), list):
        raise ValueError(f"{key}: missing legitimate API series")
    def counts(row):
        c, u = row.get("count"), row.get("uniques")
        if type(c) is not int or type(u) is not int or not 0 <= u <= c:
            raise ValueError(f"{key}: invalid total or unique count")
        return {"count": c, "uniques": u}
    result = counts(payload)
    days = {}
    for row in payload[key]:
        stamp = row.get("timestamp", "")
        if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T00:00:00Z", stamp):
            raise ValueError(f"{key}: expected midnight UTC daily buckets")
        day = datetime.fromisoformat(stamp[:-1] + "+00:00").date()
        if day in days or not captured.date()-timedelta(days=14) <= day <= captured.date():
            raise ValueError(f"{key}: duplicate or out-of-window date")
        days[day] = {"timestamp":stamp, **counts(row), "partial":day == captured.date()}
    return {**result, key:[days[k] for k in sorted(days)]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo")
    p.add_argument("views", type=Path)
    p.add_argument("clones", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--captured-at", help="Actual collection time, ISO 8601 UTC; defaults to now")
    a = p.parse_args()
    try:
        if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+",a.repo):
            raise ValueError("repo must be owner/name")
        captured = (datetime.fromisoformat(a.captured_at.replace("Z","+00:00"))
                    if a.captured_at else datetime.now(timezone.utc))
        if captured.utcoffset() != timedelta(0):
            raise ValueError("capture time must be UTC")
        if captured > datetime.now(timezone.utc) + timedelta(minutes=1):
            raise ValueError("capture cannot be in the future")
        payload = {"schema":1,"repository":a.repo,"captured_at":captured.isoformat(),
                   "window":"github_trailing_14_days","provenance":"maintainer_supplied_github_rest_json",
                   **{key:metric(json.loads(source.read_text(encoding="utf-8")),key,captured)
                      for key,source in (("views",a.views),("clones",a.clones))}}
        with a.output.open("x",encoding="utf-8") as f:
            f.write(json.dumps(payload,indent=2)+"\n")
    except (OSError, ValueError, AttributeError, TypeError) as err:
        p.exit(1, f"No snapshot written: {err}\n")

if __name__ == "__main__":
    main()
