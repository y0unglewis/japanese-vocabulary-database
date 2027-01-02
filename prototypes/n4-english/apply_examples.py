"""Add one batch of sentences. Usage: python apply_examples.py examples/batchNN.txt
Lines: expression|japanese|english, matching the next pending GUIDs in PROGRESS.json, in order.
An optional 4th field records an observation in example_issues.tsv. A line `expression|HOLD|reason` holds the note.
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
issues, held = [], []
seen = {r['example_ja'] for r in rows.values() if r['example_ja']}
for g, (e, ja, en, *note) in zip(guids, batch):
    r = rows[g]
    assert r['expression'] == e, f'order mismatch: {e} vs {r["expression"]}'
    assert not r['example_ja'] and not r['example_en'], f'refusing to overwrite {e}'
    if ja == 'HOLD':
        held.append(g); issues.append([g, e, r['reading'], r['meaning'], en, 'held: no sentence']); continue
    assert marked(ja) and marked(en), f'underline: {e}'
    assert ja not in seen, f'duplicate sentence: {ja}'
    seen.add(ja)
    r['example_ja'], r['example_en'] = ja, en
    assert on_target(r), f'underline does not match the word: {e} {ja}'
    if note: issues.append([g, e, r['reading'], r['meaning'], note[0], 'no direct English equivalent' if note[0].startswith('EN:') else 'source observation; see example sentence'])
with open('vocabulary.tsv.tmp', 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, rd.fieldnames, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows.values())
os.replace('vocabulary.tsv.tmp', 'vocabulary.tsv'); lock.add(rows)
if issues:
    new = not os.path.exists('example_issues.tsv')
    with open('example_issues.tsv', 'a', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        if new: w.writerow('guid expression reading meaning issue handling'.split())
        w.writerows(issues)
ex.setdefault('held_guids', []).extend(held)
ex['processed_guids'] += [g for g in guids if g not in held]; del ex['pending_guids'][:len(guids)]
P['coverage']['example_sentences'] = len(ex['processed_guids'])
done = len(ex['processed_guids']) + len(ex['held_guids'])
P['coverage']['example_held'] = len(ex['held_guids']); P['version'] = f'0.3.0-partial-{done}'
P['next_task'] = f'Example sentences from note {done + 1}' if ex['pending_guids'] else 'Validate and release v0.3.0, then stop.'
with open('PROGRESS.json.tmp', 'w', encoding='utf-8') as fh: json.dump(P, fh, ensure_ascii=False, indent=1)
os.replace('PROGRESS.json.tmp', 'PROGRESS.json')
print('saved', len(guids), '| done', len(ex['processed_guids']), 'held', len(ex['held_guids']), 'pending', len(ex['pending_guids']))
