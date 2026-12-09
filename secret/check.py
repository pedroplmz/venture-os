"""Validate the three discovery registers without network access."""
import csv
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path(__file__).parent / "records"
SCHEMAS = {
    "runs": "id date mission owner status output blocker next_action usage",
    "evidence": "id run lane url published accessed origin type direction buyer workflow observation workaround cost",
    "hypotheses": "id run buyer claim test kill_condition evidence_ids status",
}


def read_register(name, prefix):
    records = {}
    with (BASE / f"{name}.csv").open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != SCHEMAS[name].split():
            raise ValueError(f"{name}: unexpected header")
        for row in reader:
            key = row["id"]
            if None in row or any(not (v or "").strip() for k, v in row.items() if k != "evidence_ids"):
                raise ValueError(f"{name} line {reader.line_num}: missing or extra fields")
            if not re.fullmatch(prefix + r"[0-9]{3,}", key) or key in records:
                raise ValueError(f"{name}: invalid or duplicate ID {key}")
            records[key] = row
    return records


def require(ok, row):
    if not ok:
        raise ValueError(f"Invalid record {row['id']}")


def main():
    runs = read_register("runs", "R")
    evidence = read_register("evidence", "E")
    hypotheses = read_register("hypotheses", "H")
    for row in runs.values():
        date.fromisoformat(row["date"])
        require(row["status"] in {"complete", "partial", "blocked"}, row)
    for row in evidence.values():
        accessed = date.fromisoformat(row["accessed"])
        url = urlsplit(row["url"])
        require(row["run"] in runs and url.scheme in {"https", "http"} and url.hostname, row)
        require(row["published"] == "unknown" or date.fromisoformat(row["published"]) <= accessed, row)
        require(row["lane"] in {"supervision", "attribution", "operations"}, row)
        require(row["type"] in {"primary", "secondary"}, row)
        require(row["direction"] in {"supports", "contradicts", "context"}, row)
    for row in hypotheses.values():
        ids = set((row["evidence_ids"] or "").split())
        require(row["run"] in runs and ids <= evidence.keys(), row)
        require(row["status"] in {"open", "supported", "refuted", "inconclusive"}, row)
        require(ids or row["status"] == "open", row)
    print(f"{len(runs)} runs, {len(evidence)} observations, {len(hypotheses)} hypotheses")


if __name__ == "__main__":
    main()
