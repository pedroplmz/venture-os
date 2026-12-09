from collections import defaultdict

ACTIONS = {
    'missing': 'Trace the missing observation with the source owner.',
    'partial': 'Reconcile the open invoice balance.',
    'duplicate': 'Verify whether repeated observations represent replay or separate events.',
    'amount discrepancy': 'Check the amount and currency against the invoice.',
    'quantity mismatch': 'Verify the ordered and dispatched quantities.',
    'late': 'Check the delay against the promised deadline.',
    'pending': 'Recheck at the deadline.',
    'clean': 'Retain evidence for audit.',
    'ambiguous': 'Resolve the correlation key or allocation manually.',
    'invalid': 'Correct the source record and rerun.',
}


def classify(workflow, key, events, cutoff):
    if any(e.error for e in events):
        return 'invalid'
    expected = [e for e in events if e.row['kind'] == 'expected']
    observed = [e for e in events if e.row['kind'] == 'observed']
    if not key.strip() or len(expected) != 1:
        return 'ambiguous'
    target, = expected
    if any(e.time < target.time for e in observed):
        return 'invalid'
    if not observed:
        return 'missing' if cutoff >= target.deadline else 'pending'
    if len(observed) > 1:
        signatures = {(e.time, e.value, e.row['unit']) for e in observed}
        return 'duplicate' if len(signatures) < len(observed) else 'ambiguous'
    actual, = observed
    if actual.row['unit'] != target.row['unit']:
        return 'amount discrepancy'
    if actual.value != target.value:
        if workflow == 'order':
            return 'quantity mismatch'
        return 'partial' if actual.value < target.value else 'amount discrepancy'
    return 'late' if actual.time > target.deadline else 'clean'


def investigate(events, cutoff):
    groups = defaultdict(list)
    for event in events:
        if event.time is None or event.time <= cutoff:
            groups[event.row['workflow'], event.row['key']].append(event)
    for (workflow, key), group in sorted(groups.items()):
        status = classify(workflow, key, group, cutoff)
        owner = {'order': 'Fulfillment lead', 'invoice': 'Accounts receivable'}.get(workflow, 'Data steward')
        yield dict(workflow=workflow, key=key, status=status, owner=owner,
                   action=ACTIONS[status], evidence=[dict(source=e.source, **e.row, error=e.error) for e in group])
