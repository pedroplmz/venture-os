"""Confirmed-key snapshot analysis. No persistence, network, or evaluation inputs."""
import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction

NUMBER = re.compile(r"[0-9]{1,16}(?:\.[0-9]{1,6})?")
CURRENCY = re.compile(r"[A-Z]{3}")
ROLES = {"invoices": "invoice_id", "payments": "payment_id", "events": "event_id"}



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
    invalid_keys = defaultdict(set)
    disputed_payments = defaultdict(list)
    orphan_payments = []
    payment_exceptions = []
    unkeyed_payments = []
    role_owners = {}
    for role in ("payments", "events"):
        parent_key, child_key = keys[role]
        owners = defaultdict(list)
        role_owners[role] = owners
        for source, invoice in rows["invoices"] + unusable["invoices"]:
            value = invoice[parent_key]
            if value.strip():
                owners[value].append(source)
        linked[role] = defaultdict(list)
        for usable, records in ((True, rows[role]), (False, unusable[role])):
            for source, row in records:
                value = row[child_key]
                candidates = owners.get(value, ())
                if usable and len(candidates) == 1:
                    linked[role][candidates[0]].append((source, row))
                    continue
                invalid_keys[role].add(value)
                if usable:
                    uncertain(role, "Unmatched or ambiguous confirmed key", [(source, row)])
                if role == "payments":
                    amount = number(row, "amount")
                    currency = row.get("currency", "")
                    unapplied = (usable and value.strip() and not candidates and
                                 amount is not None and CURRENCY.fullmatch(currency))
                    payment_exceptions.append(dict(
                        disposition="unapplied_payment" if unapplied else "evidence_review",
                        rule=("No invoice in the supplied snapshot matches the confirmed reference."
                              if unapplied else
                              "Payment identity, ownership, amount, unit or currency needs review."),
                        amount=text(amount) if unapplied else None,
                        currency=currency if unapplied else None,
                        sources=[source]))
                    if candidates:
                        disputed_payments[value].append(source)
                    else:
                        orphan_payments.append(source)
                        if not value.strip():
                            unkeyed_payments.append(source)
        for owner, invoice in unusable["invoices"]:
            if linked[role].get(owner):
                uncertain(role, "Linked invoice identity is unreliable", linked[role][owner])

    comparable = []
    outcomes = []
    conflicts = defaultdict(list)
    occupied = {r.get("invoice_id") for _, r in rows["invoices"] + unusable["invoices"]}
    for source, row in unusable["invoices"]:
        identifier = row.get("invoice_id", "")
        if not identifier.strip():
            identifier = source
            while identifier in occupied:
                identifier = "row:" + identifier
            occupied.add(identifier)
        refs = [source]
        for role in ("payments", "events"):
            refs.extend(s for s, _ in linked[role][source])
        conflicts[identifier].extend(refs)
    for identifier, refs in conflicts.items():
        outcomes.append(dict(case_id=identifier, state="unresolved", rule="Missing or conflicting invoice identity.",
                             sources=refs, amount=None, currency=None, hypotheses=[]))
    abstained = len({r.get("invoice_id") or s for s, r in unusable["invoices"]})
    for source, invoice in rows["invoices"]:
        payments = linked["payments"][source]
        events = linked["events"][source]
        amount = number(invoice, "amount")
        currency = invoice.get("currency", "")
        amounts = [number(row, "amount") for _, row in payments]
        complete = invoice.get("payment_scope", "").strip().lower() == "complete"
        refs = [source] + [s for s, _ in payments] + [s for s, _ in events]
        reason = None
        # A named out-of-domain payment cannot erase an independently linked sum.
        # For an empty match set it does prevent treating absence as proven zero.
        uncertain_owners = unkeyed_payments if payments else orphan_payments
        payment_key = invoice[keys["payments"][0]]
        owners = role_owners["payments"].get(payment_key, ())
        disputed = disputed_payments.get(payment_key, ())
        ownership_counts = None
        if len(owners) != 1 or disputed or uncertain_owners:
            reason = "Payment ownership is missing, ambiguous or conflicting."
            ownership_counts = dict(owner_rows=len(owners), disputed_payments=len(disputed),
                                    unassigned_payments=len(uncertain_owners))
            # Shared ambiguity groups can contain thousands of rows per case.
            # Include representative references; source_records retains every row.
            refs.extend(owners[:2])
            refs.extend(disputed[:2])
            refs.extend(uncertain_owners[:2])
        elif amount is None or not CURRENCY.fullmatch(currency):
            reason = "Invoice amount, unit or currency is invalid."
        elif any(a is None for a in amounts):
            reason = "Linked payment amount or unit is invalid."
        elif any(row.get("currency") != currency for _, row in payments):
            reason = "Linked currencies are missing or incompatible. No FX conversion was applied."
        elif not payments and not complete:
            reason = "No linked payment and no attestation that the extract covers this invoice."
        if reason:
            abstained += 1
            outcomes.append(dict(case_id=invoice["invoice_id"], state="unresolved", rule=reason,
                                 sources=list(dict.fromkeys(refs)), amount=None, currency=None, hypotheses=[]))
            if ownership_counts is not None:
                outcomes[-1]["ownership_counts"] = ownership_counts
            uncertain("invoices", f"Unmeasured gap: {reason}", [(source, invoice)])
            uncertain("payments", "Excluded from financial attribution", payments)
            uncertain("events", "Excluded from gap-associated time", events)
            continue
        paid = sum(amounts, Decimal(0))
        gap = amount - paid
        if gap == 0:
            state, rule = "clean", "Observed payments reconcile to the invoice in its currency."
        elif gap < 0:
            state, rule = "confirmed_discrepancy", "Observed distinct payments already exceed the invoice amount."
        elif complete:
            state, rule = "confirmed_discrepancy", "Invoice attests complete payment scope and the same-currency total is short."
        else:
            state, rule = "suspected_discrepancy", "Observed payments fall short, but payment scope is unverified or incomplete."
        outcomes.append(dict(case_id=invoice["invoice_id"], state=state, rule=rule, sources=refs,
                             amount=text(gap), currency=currency, hypotheses=[]))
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
            coverage = "complete" if len(durations) == len(events) and invoice[keys["events"][0]] not in invalid_keys["events"] else "partial"
        comparable.append(dict(duration_coverage=coverage, case=invoice["invoice_id"], channel=invoice.get("channel", ""), currency=currency,
                               amount=amount, paid=paid, gap=amount-paid, minutes=sum(durations) if durations else None,
                               statuses=statuses, complete_statuses=invoice[keys["events"][0]] not in invalid_keys["events"] and all(
                                   r.get("status", "").strip() for _, r in events), sources=[source]+[s for s, _ in payments]+[s for s, _ in events]))
    for case in comparable:
        owner = case["sources"][0]
        times = [aware_time(row.get("payment_time")) for _, row in linked["payments"][owner]]
        bounds = (min(times), max(times)) if times and None not in times else None
        case["time_orders"] = {
            code: temporal_order([sources[ref] for ref in refs], bounds)
            for code, refs in case["statuses"].items()
        }
    return comparable, unknowns, replays, abstained, sources, outcomes, payment_exceptions


def aware_time(value):
    if not value:
        return None
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo is not None else None


def temporal_order(events, bounds):
    times = [aware_time(row.get("event_time")) for row in events]
    if not bounds or not times or None in times:
        return "unknown"
    if max(times) < bounds[0]:
        return "before_payments"
    if min(times) > bounds[1]:
        return "after_payments"
    return "overlap_or_tie"


def cohorts(cases, direction):
    totals = defaultdict(Counter)
    exposed = defaultdict(Counter)
    examples = {}
    first = {}
    unmatched = {}
    for case in cases:
        if case["gap"] is None or not case["statuses"] or not case["complete_statuses"]:
            continue
        gap = case["gap"] < 0 if direction == "excess" else case["gap"] > 0
        statuses = case["statuses"]
        trace = case["sources"][:2]
        for channel in {None, case["channel"]}:
            group = case["currency"], channel
            totals[group][gap] += 1
            cell = group, gap
            exemplar = trace + [next(iter(statuses.values()))[0]]
            if cell not in first:
                first[cell] = exemplar
                unmatched[cell] = set(statuses)
            # For a status absent from the first case, that case is its control.
            # Otherwise retain one subsequent control; no per-case Cartesian join.
            for code in unmatched[cell].difference(statuses):
                examples[group, code, False, gap] = exemplar
                unmatched[cell].remove(code)
            for code, refs in statuses.items():
                exposed[group, code][gap] += 1
                examples.setdefault((group, code, True, gap), trace + [refs[0]])
    return (totals, exposed), (examples, first)


def rates(counts, group, code):
    totals, exposed = counts
    pos = exposed[group, code][True]
    n = sum(exposed[group, code].values())
    neg = totals[group][True] - pos
    m = sum(totals[group].values()) - n
    delta = Fraction(pos, n) - Fraction(neg, m) if n and m else None
    return dict(exposed=n, exposed_with_gap=pos, unexposed=m, unexposed_with_gap=neg), delta


def hypotheses(case, direction, counts, evidence):
    outcome = "overpayment" if direction == "excess" else "shortfall"
    examples, first = evidence
    result = []
    currency, channel = case["currency"], case["channel"]
    for code, observed in case["statuses"].items():
        group = currency, channel
        count, delta = rates(counts, group, code)
        matched = bool(channel) and delta is not None
        if not matched:
            group = currency, None
            count, delta = rates(counts, group, code)
        n, m = count["exposed"], count["unexposed"]
        pos, neg = count["exposed_with_gap"], count["unexposed_with_gap"]
        refs = [observed[0]]
        for exposure, gap, size in ((True, False, n-pos), (False, True, neg),
                                    (False, False, m-neg), (True, True, pos)):
            if size:
                ref = examples.get((group, code, exposure, gap), first[group, gap])
                refs.extend(ref)
        order = case.get("time_orders", {}).get(code, "unknown")
        cohort = f"{currency}, channel {channel}" if matched else f"{currency}, all channels"
        result.append(dict(code=code, direction=direction, feature={"field": "status", "value": code},
                           title=f"Is status ‘{code}’ associated with observed {outcome}s?",
                           basis="Association", time_order=order, comparison=count,
                           support=f"Observed {outcome} frequency: {pos}/{n} exposed versus {neg}/{m} unexposed ({cohort}).",
                           conflict=f"{n-pos} exposed invoices had no observed {outcome}; {neg} unexposed invoices had an observed {outcome}.",
                           uncertainty="An observed association cannot establish causation. Small groups, incomplete extracts and shared workflow steps may explain the contrast.",
                           test="Check the event timeline, later payments and comparable unaffected invoices.",
                           score=None if delta is None else round(float(delta), 6),
                           ranking=f"Observed risk difference ({cohort}); events after all recorded payments rank last.",
                           sources=list(dict.fromkeys(refs))))
    result.sort(key=lambda h: (h["time_order"] == "after_payments", h["score"] is None,
                               -(h["score"] or 0), h["time_order"] != "before_payments", h["code"]))
    leaders = [h["code"] for h in result[:4]]
    for h in result:
        h["alternatives"] = [code for code in leaders if code != h["code"]][:3]
    return result


def analyze(tables, keys):
    """Analyze only the two confirmed exact-equality relationships."""
    for role in ("payments", "events"):
        pair = keys.get(role)
        if not isinstance(pair, (tuple, list)) or len(pair) != 2 or pair[0] not in tables["invoices"][0] or pair[1] not in tables[role][0]:
            raise ValueError(f"Confirm a valid invoice and {role} key before analysis.")
    cases, unknowns, replays, abstained, sources, outcomes, payment_exceptions = investigate(tables, keys)
    comparisons = {"shortfall": cohorts(cases, "shortfall")}
    if any(case["gap"] < 0 for case in cases):
        comparisons["excess"] = cohorts(cases, "excess")
    outcomes_by_id = {item["case_id"]: item for item in outcomes}
    findings = []
    totals = Counter()
    confirmed, suspected, excess = Counter(), Counter(), Counter()
    measured_minutes = Decimal(0)
    for outcome in outcomes:
        outcome["disposition"] = "no_action" if outcome["state"] == "clean" else "evidence_review"
    for case in sorted(cases, key=lambda c: (c["currency"], -c["gap"], -(c["minutes"] or 0), c["case"])):
        outcome = outcomes_by_id[case["case"]]
        if case["gap"] != 0:
            direction = "excess" if case["gap"] < 0 else "shortfall"
            outcome["hypotheses"] = hypotheses(case, direction, *comparisons[direction])
        if case["gap"] < 0:
            outcome["disposition"] = "cash_application"
            excess[case["currency"]] -= case["gap"]
            continue
        if case["gap"] == 0:
            continue
        if outcome["state"] == "confirmed_discrepancy":
            outcome["disposition"] = "collections_review"
            confirmed[case["currency"]] += case["gap"]
        else:
            suspected[case["currency"]] += case["gap"]
        totals[case["currency"]] += case["gap"]
        measured_minutes += case["minutes"] or 0
        finding = {key:value for key,value in case.items() if key not in ("statuses", "complete_statuses", "time_orders")}
        for field in ("amount", "paid", "gap", "minutes"):
            finding[field] = text(case[field])
        finding.update(formula=f"{finding['amount']} − {finding['paid']} = {finding['gap']} {finding['currency']} (invoice minus distinct same-currency payments).",
                       hypotheses=outcome["hypotheses"], state=outcome["state"], rule=outcome["rule"])
        findings.append(finding)
    ops = sorted((f for f in findings if f["minutes"] is not None),
                 key=lambda f: (-Decimal(f["minutes"]), f["case"]))
    for rank, finding in enumerate(ops, 1):
        finding["minutes_rank"] = rank
    return dict(cases=sorted(outcomes, key=lambda item: item["case_id"]), findings=findings,
                payment_exceptions=payment_exceptions, unknowns=unknowns, source_records=sources,
                summary=dict(partial_duration_findings=sum(f["duration_coverage"] == "partial" for f in findings),
                             unknown_duration_findings=sum(f["duration_coverage"] == "unknown" for f in findings),
                             findings=len(findings), comparable_cases=len(cases), abstained_cases=abstained,
                             gap_by_currency={c:text(v) for c,v in totals.items()},
                             confirmed_shortfall_by_currency={c:text(v) for c,v in confirmed.items()},
                             suspected_shortfall_by_currency={c:text(v) for c,v in suspected.items()},
                             overpayment_by_currency={c:text(v) for c,v in excess.items()},
                             minutes=text(measured_minutes),
                             replays={role:replays[role] for role in ROLES}))
