"""Confirmed-key snapshot analysis. No persistence, network, or evaluation inputs."""
import re
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction

NUMBER = re.compile(r"[0-9]{1,16}(?:\.[0-9]{1,6})?")
CURRENCY = re.compile(r"[A-Z]{3}")
ROLES = {"invoices": "invoice_id", "payments": "payment_id", "events": "event_id"}
SIGNALS = {"retry": "Are retries associated with shortfalls?", "blocked": "Are workflow blocks associated with shortfalls?"}


def number(row, field):
    unit, expected = ("duration_unit", "minutes") if field == "minutes" else ("amount_unit", "major")
    value = row.get(field, "")
    if row.get(unit, expected) == expected and NUMBER.fullmatch(value):
        return Decimal(value)
    return None


def text(value):
    return None if value is None else format(value, "f")


def investigate(tables, keys):
    sources = {f"{role}:{line}": row for role in ROLES for line, row in tables[role][1]}
    unknowns = []
    replays = Counter()
    rows = {}
    unusable = defaultdict(list)

    def uncertain(role, reason, entries):
        for source, row in entries:
            unknowns.append(dict(reason=reason, sources=[source], amount=row.get("amount"),
                                 currency=row.get("currency"), amount_unit=row.get("amount_unit", "major") if "amount" in row else None,
                                 minutes=text(number(row, "minutes")),
                                 duration=row.get("minutes"), duration_unit=row.get("duration_unit", "minutes")))

    for role, id_field in ROLES.items():
        groups = defaultdict(list)
        rows[role] = []
        for line, row in tables[role][1]:
            groups[row.get(id_field, "")].append((f"{role}:{line}", row))
        for identifier, group in groups.items():
            first = group[0]
            if not identifier.strip() or any(record != first[1] for _, record in group):
                uncertain(role, f"Missing or conflicting {id_field}", group)
                unusable[role].extend(group)
                continue
            rows[role].append(first)
            replays[role] += len(group) - 1
            if len(group) > 1:
                uncertain(role, f"Exact replay excluded; original {first[0]}", group[1:])

    linked = {}
    blocked = defaultdict(set)
    for role in ("payments", "events"):
        parent_key, child_key = keys[role]
        owners = defaultdict(set)
        for source, invoice in rows["invoices"] + unusable["invoices"]:
            value = invoice[parent_key]
            if value.strip():
                owners[value].add(source)
        linked[role] = defaultdict(list)
        for source, row in rows[role]:
            candidates = owners.get(row[child_key], ())
            if len(candidates) == 1:
                owner, = candidates
                linked[role][owner].append((source, row))
            else:
                uncertain(role, "Unmatched or ambiguous confirmed key", [(source, row)])
        for _, row in unusable[role]:
            blocked[role].update(owners.get(row[child_key], ()))
        for owner, invoice in unusable["invoices"]:
            if linked[role].get(owner):
                uncertain(role, "Linked invoice identity is unreliable", linked[role][owner])

    comparable = []
    abstained = len({r.get("invoice_id") or s for s, r in unusable["invoices"]})
    for source, invoice in rows["invoices"]:
        payments = linked["payments"][source]
        events = linked["events"][source]
        amount = number(invoice, "amount")
        currency = invoice.get("currency", "")
        amounts = [number(row, "amount") for _, row in payments]
        if (amount is None or not CURRENCY.fullmatch(currency) or source in blocked["payments"] or not payments
                or any(a is None for a in amounts) or any(row.get("currency") != currency for _, row in payments)):
            abstained += 1
            uncertain("invoices", "Unmeasured gap: missing, ambiguous, invalid or incompatible payment evidence", [(source, invoice)])
            uncertain("payments", "Excluded from financial attribution", payments)
            uncertain("events", "Excluded from gap-associated time", events)
            continue
        paid = sum(amounts)
        statuses = defaultdict(list)
        durations = []
        for event_source, event in events:
            status = event.get("status", "").strip().lower()
            if status:
                statuses[status].append(event_source)
            duration = number(event, "minutes")
            if duration is None:
                uncertain("events", "Duration or unit unknown; excluded from measured minutes", [(event_source, event)])
            else:
                durations.append(duration)
        if not events:
            uncertain("invoices", "No usable linked downstream event; cause and duration unknown", [(source, invoice)])
        coverage = "unknown"
        if durations:
            coverage = "complete" if len(durations) == len(events) and source not in blocked["events"] else "partial"
        comparable.append(dict(duration_coverage=coverage, case=invoice["invoice_id"], channel=invoice.get("channel", ""), currency=currency,
                               amount=amount, paid=paid, gap=amount-paid, minutes=sum(durations) if durations else None,
                               statuses=statuses, complete_statuses=source not in blocked["events"] and all(
                                   r.get("status", "").strip() for _, r in events), sources=[source]+[s for s, _ in payments]+[s for s, _ in events]))
    return comparable, unknowns, replays, abstained, sources


def cohorts(cases):
    counts = defaultdict(Counter)
    examples = {}
    for case in cases:
        if not case["statuses"] or not case["complete_statuses"]:
            continue
        gap = case["gap"] > 0
        for code in SIGNALS:
            exposed = code in case["statuses"]
            for channel in (None, case["channel"]):
                key = (channel, code)
                counts[key][exposed, gap] += 1
                # One traceable invoice/payment/event exemplar for each cell.
                example = (case["statuses"].get(code) or next(iter(case["statuses"].values())))[0]
                examples.setdefault((key, exposed, gap), [case["sources"][0], case["sources"][1], example])
    return counts, examples


def rates(count):
    pos, neg = (count[True, True], count[False, True])
    exposed, unexposed = pos + count[True, False], neg + count[False, False]
    delta = Fraction(pos, exposed) - Fraction(neg, unexposed) if exposed and unexposed else None
    return f"{pos}/{exposed} exposed versus {neg}/{unexposed} unexposed", delta


def hypotheses(case, counts, examples):
    result = []
    for code, title in SIGNALS.items():
        if code not in case["statuses"]:
            continue
        group = (case["channel"], code)
        pooled = (None, code)
        overall, overall_delta = rates(counts[pooled])
        matched, matched_delta = rates(counts[group])
        use_group = bool(case["channel"]) and matched_delta is not None
        key = group if use_group else pooled
        delta = matched_delta if use_group else overall_delta
        count = counts[key]
        refs = [case["statuses"][code][0]]
        for cell in ((True, False), (False, True), (False, False), (True, True)):
            refs.extend(examples.get((key, *cell), []))
        result.append(dict(code=code, title=title, basis="Association",
                           support=f"Shortfall frequency: {overall} overall; {matched} within channel {case['channel'] or '(missing)'}. Cohorts require a recorded status and exclude incomplete or conflicting event identities.",
                           conflict=f"{count[True, False]} exposed invoices had no shortfall; {count[False, True]} unexposed invoices had a shortfall. Partial event feeds and channel mix can distort the comparison.",
                           test=f"Check event order and later settlement for {code} and same-channel controls. Reject if events follow settlement or comparable unaffected invoices show the same delay.",
                           score=None if delta is None else round(float(delta), 6),
                           ranking="within-channel risk difference" if use_group else "pooled risk difference; within-channel contrast unavailable",
                           sources=list(dict.fromkeys(refs))))
    return sorted(result, key=lambda h: (h["score"] is None, -(h["score"] or 0), h["code"]))


def analyze(tables, keys):
    """Analyze only the two confirmed exact-equality relationships."""
    for role in ("payments", "events"):
        pair = keys.get(role)
        if not isinstance(pair, (tuple, list)) or len(pair) != 2 or pair[0] not in tables["invoices"][0] or pair[1] not in tables[role][0]:
            raise ValueError(f"Confirm a valid invoice and {role} key before analysis.")
    cases, unknowns, replays, abstained, sources = investigate(tables, keys)
    counts, examples = cohorts(cases)
    findings = []
    totals = Counter()
    measured_minutes = Decimal(0)
    for case in sorted(cases, key=lambda c: (c["currency"], -c["gap"], -(c["minutes"] or 0), c["case"])):
        if case["gap"] <= 0:
            continue
        totals[case["currency"]] += case["gap"]
        measured_minutes += case["minutes"] or 0
        finding = {key:value for key,value in case.items() if key not in ("statuses", "complete_statuses")}
        for field in ("amount", "paid", "gap", "minutes"):
            finding[field] = text(case[field])
        finding.update(formula=f"{finding['amount']} − {finding['paid']} = {finding['gap']} {finding['currency']} (invoice minus distinct same-currency payments).",
                       hypotheses=hypotheses(case, counts, examples))
        findings.append(finding)
    ops = sorted((f for f in findings if f["minutes"] is not None),
                 key=lambda f: (-Decimal(f["minutes"]), f["case"]))
    for rank, finding in enumerate(ops, 1):
        finding["minutes_rank"] = rank
    return dict(findings=findings, unknowns=unknowns, source_records=sources,
                summary=dict(partial_duration_findings=sum(f["duration_coverage"] == "partial" for f in findings),
                             unknown_duration_findings=sum(f["duration_coverage"] == "unknown" for f in findings),
                             findings=len(findings), comparable_cases=len(cases), abstained_cases=abstained,
                             gap_by_currency={c:text(v) for c,v in totals.items()}, minutes=text(measured_minutes),
                             replays={role:replays[role] for role in ROLES}))
