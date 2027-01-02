"""After a QA batch: static integrity check (no Anki needed) and regenerate HANDOFF.md. Usage: python finish.py"""
import csv, json, os, sqlite3, tempfile, zipfile, glob
import lock
from common import C, rows
data = rows(); by = {r['guid']: r for r in data}
corr = list(csv.DictReader(open('corrections.tsv', encoding='utf-8'), delimiter='\t'))
d = tempfile.mkdtemp(); zipfile.ZipFile(C['source_apkg']).extract('collection.anki2', d)
src = sqlite3.connect(os.path.join(d, 'collection.anki2')).execute('select guid,flds,tags from notes order by id').fetchall()
assert [s[0] for s in src] == [r['guid'] for r in data] and len(by) == C['notes']
fix = {}
for c in corr: fix[c['guid'], c['field']] = (fix.get((c['guid'], c['field']), (c['old_value'],))[0], c['new_value'])
for guid, flds, tags in src:
    assert tags.strip() == by[guid]['tags']
    for k, v in zip(('expression', 'reading', 'meaning'), flds.split('\x1f')):
        old, new = fix.get((guid, k), (v, v)); assert old == v and by[guid][k] == new, (guid, k)
for (guid, k), (_, new) in fix.items(): assert by[guid][k] == new, (guid, k)
lock.verify(by); assert len(lock.load()) == C['notes']
P = json.load(open('PROGRESS.json', encoding='utf-8')); pend = set(P['linguistic_review']['pending_guids'])
nums = [i + 1 for i, r in enumerate(data) if r['guid'] in pend]; done = C['notes'] - len(nums)
queue = sum(1 for _ in open('review_queue.tsv', encoding='utf-8')) - 1
batch = len(glob.glob('qa/batch_*.py'))
nxt = (f'the first {min(100, len(nums))} of `linguistic_review.pending_guids` (notes {nums[0]} to {nums[:100][-1]}, skipping reviewed ones)' if nums else 'none')
open('HANDOFF.md', 'w', encoding='utf-8').write(f"""# Handoff: N4 v0.4.0 linguistic QA, batch {batch} done

Reviewed {done} of {C['notes']}; {len(nums)} pending. Corrections: {len(corr)}. Open queue items: {queue}. Next batch: {nxt}.
Do not re-review completed notes. Latest APKG is still v0.3.0 and does NOT contain the corrections.

1. Read PROJECT_CONTEXT.md, corrections.tsv and review_queue.tsv.
2. Write qa/batch_{batch + 1:02d}.py like batch_{batch:02d}.py (BATCH, ORDER, FIX, QUEUE, RESOLVED). qa.py expects 100 notes per batch;
   relax that assert for the last, shorter batch. Run `python qa.py qa/batch_{batch + 1:02d}.py`.
3. To correct a sentence: first remove its GUID from examples_lock.json and add a row to example_revisions.tsv, run qa.py, then `python lock.py add`.
4. `python finish.py`, then `python checkpoint.py OUT.zip`. Stop after each batch.

After all {C['notes']}: set version, output_apkg, build_mod and previous_release_apkg in config.json, build with build.py (anki==26.11),
extend validate.py, run the full tests. v0.3.0 itself was never tested with Anki, and the corrections code in build.py has not been run.
""")
print('static OK; reviewed', done, 'pending', len(nums), 'corrections', len(corr), 'queue', queue, 'next', nums[:1])
