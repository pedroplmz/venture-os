"""Offline, case-level benchmark for P003. Run with python3 benchmark.py."""
import csv
import io
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
ROLES = ("invoices", "payments", "events")
KEYS = {role: ["invoice_id", "invoice_ref"] for role in ("payments", "events")}


def load_files():
    return {role: (ROOT / "evaluation" / "inputs" / f"{role}.csv").read_text(encoding="utf-8")
            for role in ROLES}


def score(labels, predictions, abstentions):
    universe = set(labels)
    positives = {case for case, cause in labels.items() if cause}
    flagged = set(predictions)
    if (flagged | abstentions) - universe:
        raise ValueError("Unexpected predicted case outside evaluation population")
    tp, fp, fn = len(flagged & positives), len(flagged - positives), len(positives - flagged)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": len(universe - flagged - positives),
            "precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "recall": round(tp / len(positives), 3) if positives else None,
            "false_positives": sorted(flagged - positives), "misses": sorted(positives - flagged),
            "abstained": sorted(abstentions), "cause_denominator": len(positives),
            "top1": sum(labels[c] in predictions.get(c, [])[:1] for c in positives),
            "top2": sum(labels[c] in predictions.get(c, [])[:2] for c in positives),
            "without_hypothesis": sorted(c for c in flagged if not predictions[c])}


def reconcile(files, analyst=False):
    """Two deterministic baselines. Each runs from the same observed CSV strings."""
    records = {role: list(csv.DictReader(io.StringIO(files[role]))) for role in ROLES}
    payments, events = defaultdict(list), defaultdict(list)
    for row in records['payments']:
        payments[row['invoice_ref']].append(row)
    for row in records['events']:
        events[row['invoice_ref']].append(row['status'])
    flags, abstentions = {}, set()
    for invoice in records['invoices']:
        case = invoice['invoice_id']
        entries = payments[case]
        if analyst:
            entries = {p['payment_id']: p for p in entries if p['currency'] == invoice['currency']}.values()
        try:
            paid = sum(Decimal(p['amount']) for p in entries)
            gap = Decimal(invoice['amount']) - paid
        except InvalidOperation:
            abstentions.add(case)
            continue
        if gap > 0:
            flags[case] = ([s for s in ('blocked', 'retry') if s in events[case]] if analyst else [])
    return flags, abstentions


def investigate(files):
    from workspace_server import dispatch
    dispatch("/profile", {"files": files})
    response = dispatch("/investigate", {"files": files, "keys": KEYS, "confirmed": True})
    flags = {f['case']: [item['code'] for item in f['hypotheses']] for f in response['findings']}
    abstentions = {response['source_records'][src]['invoice_id']
                   for row in response['unknowns'] if row['reason'].startswith('Unmeasured gap')
                   for src in row['sources']}
    if len(abstentions) != response['summary']['abstained_cases']:
        raise RuntimeError("Benchmark cannot resolve every abstention to a case")
    return flags, abstentions


def main():
    files = load_files()
    methods = {"simple reconciliation": reconcile,
               "manual analyst proxy": lambda f: reconcile(f, analyst=True),
               "P003": investigate}
    predictions, timings = {}, {}
    for name, predict in methods.items():
        predictions[name] = predict(files)  # Also warms imports and filesystem caches.
        durations = []
        for _ in range(21):
            start = perf_counter_ns()
            repeat = predict(files)
            durations.append(perf_counter_ns() - start)
            if repeat != predictions[name]:
                raise RuntimeError(f"Inconsistent predictions in {name}")
        timings[name] = round(median(durations) / 1e6, 3)
    # Grade after all methods have frozen their predictions.
    with (ROOT / 'evaluation' / 'truth.csv').open(encoding='utf-8', newline='') as f:
        labels = {row['case']: row['cause'] for row in csv.DictReader(f)}
    observed = {row['invoice_id'] for row in csv.DictReader(io.StringIO(files['invoices']))}
    if observed != set(labels):
        raise ValueError("Truth must cover exactly the distinct invoice population")
    results = {name: dict(score(labels, *predictions[name]), median_ms=timings[name]) for name in methods}
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
