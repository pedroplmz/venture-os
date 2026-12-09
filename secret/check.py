"""Validate the three discovery registers without network access."""
import argparse
import csv
import sys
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


def read_register(base, name, prefix):
    records = {}
    with (base / f"{name}.csv").open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        fields = SCHEMAS[name].split()
        if reader.fieldnames != fields and not (name == "evidence" and reader.fieldnames == fields + ["confidence"]):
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


def validate(base):
    runs = read_register(base, "runs", "R")
    evidence = read_register(base, "evidence", "E")
    hypotheses = read_register(base, "hypotheses", "H")
    for row in runs.values():
        date.fromisoformat(row["date"])
        require(row["status"] in {"complete", "partial", "blocked"}, row)
    for row in evidence.values():
        accessed = date.fromisoformat(row["accessed"])
        url = urlsplit(row["url"])
        require(row.get("confidence", "unknown") in {"unknown", "low", "medium", "high"}, row)
        require(url.username is None and url.password is None, row)
        url.port  # Check port syntax before grouping URLs.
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
    return runs, evidence, hypotheses


def source_key(row):
    url = urlsplit(row["url"])
    port = url.port
    if (url.scheme, port) in {("http", 80), ("https", 443)}:
        port = None
    return url.scheme, url.hostname, port, url.path or "/", url.query


def source_groups(rows):
    groups = {}
    for row in rows:
        groups.setdefault(source_key(row), []).append(row)
    return groups.values()


def briefing(evidence, hypotheses):
    print("# Evidence briefing")
    print(f"{len(evidence)} observations across {len(source_groups(evidence.values()))} source URLs")
    linked = set()
    for claim in hypotheses.values():
        print(f"\n## {claim['id']} — {claim['claim']} ({claim['status']})")
        print(f"Buyer: {claim['buyer']}")
        rows = [evidence[key] for key in dict.fromkeys(claim["evidence_ids"].split())]
        linked.update(row["id"] for row in rows)
        print(f"{len(source_groups(rows))} source URLs; "
              f"{len({r['origin'] for r in rows if r['type'] == 'primary' and r['origin'] != 'unknown'})} known primary origins")
        for row in rows:
            print(f"- {row['id']} [{row['direction']}] {row['observation']} "
                  f"(workaround: {row['workaround']}, cost: {row['cost']}, "
                  f"observation confidence: {row.get('confidence', 'unknown')}). {row['url']}")
        print(f"Test: {claim['test']}. Kill condition: {claim['kill_condition']}.")
    print("Unlinked observations:", ", ".join(key for key in evidence if key not in linked) or "none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=["validate", "dedupe", "brief"], default="validate")
    parser.add_argument("--records", type=Path, default=BASE, help="directory containing the three register CSVs")
    args = parser.parse_args()
    try:
        runs, evidence, hypotheses = validate(args.records)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Validation failed: {error}\n")
    if args.command == "brief":
        briefing(evidence, hypotheses)
    elif args.command == "dedupe":
        writer = csv.writer(sys.stdout)
        writer.writerow(["source_url", "evidence_ids"])
        for group in source_groups(evidence.values()):
            writer.writerow([group[0]["url"], " ".join(row["id"] for row in group)])
    else:
        print(f"{len(runs)} runs, {len(evidence)} observations, {len(hypotheses)} hypotheses")


if __name__ == "__main__":
    main()
