"""Add one batch of sentences. Usage: python apply_examples.py examples/batchNN.txt
Lines: expression|japanese|english, matching the next pending GUIDs in PROGRESS.json, in order.
An optional 4th field records a source-definition problem in source_issues.tsv.
Never overwrites a filled cell. Saves vocabulary.tsv, the lock and PROGRESS.json."""
import csv, json, os, re, sys
import lock
from checks import marked, on_target
rd = csv.DictReader(open('vocabulary.tsv', encoding='utf-8'), delimiter='\t'); rows = {r['guid']: r for r in rd}
lock.verify(rows)
P = json.load(open('PROGRESS.json', encoding='utf-8')); ex = P['examples']
batch = [l.rstrip('\n').split('|') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
guids = ex['pending_guids'][:len(batch)]
assert len(guids) == len(batch)
issues = []
for g, (e, ja, en, *note) in zip(guids, batch):
    r = rows[g]
    assert r['expression'] == e, f'order mismatch: {e} vs {r["expression"]}'
    assert not r['example_ja'] and not r['example_en'], f'refusing to overwrite {e}'
    assert marked(ja) and marked(en), f'underline: {e}'
    r['example_ja'], r['example_en'] = ja, en
    assert on_target(r), f'underline does not match the word: {e} {ja}'
    if note: issues.append([g, e, r['meaning'], note[0], 'see example sentence'])
with open('vocabulary.tsv.tmp', 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, rd.fieldnames, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows.values())
os.replace('vocabulary.tsv.tmp', 'vocabulary.tsv'); lock.add(rows)
if issues:
    with open('source_issues.tsv', 'a', encoding='utf-8', newline='') as fh:
        csv.writer(fh, delimiter='\t', lineterminator='\n').writerows(issues)
ex['processed_guids'] += guids; del ex['pending_guids'][:len(guids)]
P['coverage']['example_sentences'] = len(ex['processed_guids'])
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', len(guids), 'total', len(ex['processed_guids']))
