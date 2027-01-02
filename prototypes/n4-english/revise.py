"""Revise sentences written after the accepted partial-100. Usage: python revise.py FILE
Lines: expression|japanese|english|reason. Logs old and new text in example_revisions.tsv and re-locks."""
import csv, json, os, sys
import lock
from checks import marked, on_target
from common import COLS, rows, write_tsv
data = rows(); by = {r['guid']: r for r in data}; lock.verify(by)
accepted = {r['guid'] for r in csv.DictReader(open('baseline/vocabulary-partial-100.tsv', encoding='utf-8'), delimiter='\t') if r['example_ja']}
log, lk = [], lock.load()
for line in open(sys.argv[1], encoding='utf-8'):
    e, ja, en, why = line.rstrip('\n').split('|')
    r, = [r for r in data if r['expression'] == e and r['example_ja'] and r['guid'] not in accepted]
    old = [r['example_ja'], r['example_en']]
    r['example_ja'], r['example_en'] = ja, en
    assert marked(ja) and marked(en) and on_target(r), e
    log.append([r['guid'], e, *old, ja, en, why]); del lk[r['guid']]
assert len({r['example_ja'] for r in data if r['example_ja']}) == sum(bool(r['example_ja']) for r in data)
write_tsv('vocabulary.tsv', COLS, data)
json.dump(lk, open(lock.PATH, 'w'), indent=0); lock.add(by)
new = not os.path.exists('example_revisions.tsv')
with open('example_revisions.tsv', 'a', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    if new: w.writerow('guid expression old_ja old_en new_ja new_en reason'.split())
    w.writerows(log)
print('revised', len(log))
