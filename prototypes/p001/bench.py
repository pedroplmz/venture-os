"""Score frozen held-out labels against timed CSV parsing and investigation."""
import csv
from time import perf_counter

from adapter import instant, load
from demo import AS_OF, ROOT
from engine import investigate

folder = ROOT / 'heldout'
with (folder / 'labels.csv').open() as stream:
    labels = {(r['workflow'], r['key']): r['status'] for r in csv.DictReader(stream)}
start = perf_counter()
actual = {(r['workflow'], r['key']): r['status']
          for r in investigate(load(folder / 'events.csv'), instant(AS_OF))}
elapsed = perf_counter() - start
ordinary = {'clean', 'pending'}
for workflow in ('invoice', 'order'):
    tp = fp = fn = tn = ambiguous = 0
    for key in sorted(set(labels) | set(actual)):
        if key[0] != workflow:
            continue
        want, got = labels.get(key), actual.get(key)
        if want != got:
            print('FAILED', key, want, got)
        if want == 'ambiguous':
            ambiguous += 1
            continue
        positive = want is not None and want not in ordinary
        alerted = got is not None and got not in ordinary | {'ambiguous'}
        tp += positive and alerted
        fp += alerted and not positive
        fn += positive and not alerted
        tn += not positive and not alerted
    print(f'{workflow}: TP={tp} FP={fp} FN={fn} TN={tn} ambiguous={ambiguous} '
          f'precision={tp/(tp+fp):.2%} recall={tp/(tp+fn):.2%}')
print(f'{len(labels)} labels, {len(actual)} findings, {elapsed:.6f}s')
