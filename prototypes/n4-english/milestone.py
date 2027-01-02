"""Build the APKG with the examples finished so far, test the upgrade, save the checkpoint. Usage: python milestone.py"""
import json, os, shutil, subprocess, sys, time
import lock
from checks import marked, on_target
from common import *
OUT = '/mnt/user-data/outputs'; os.makedirs(OUT, exist_ok=True)
P = json.load(open('PROGRESS.json', encoding='utf-8')); ex = P['examples']
done, held = len(ex['processed_guids']), len(ex.get('held_guids', [])); n = done + held
tag = '0.3.0' if n == C['notes'] else f'0.3.0-partial-{n}'
old = C['output_apkg']
C.update(version=tag, output_apkg=f'ocean-and-ember-jlpt-n4-v{tag}.apkg', build_mod=max(C['build_mod'] + 1, int(time.time())))
json.dump(C, open('config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if old not in (C['previous_release_apkg'], C['output_apkg']) and os.path.exists(old): os.remove(old)
data = {r['guid']: r for r in rows()}; lock.verify(data); assert set(lock.load()) == set(ex['processed_guids'])
for g in ex['processed_guids']: assert marked(data[g]['example_ja']) and marked(data[g]['example_en']) and on_target(data[g])
subprocess.run([sys.executable, 'build.py'], check=True, stdout=subprocess.DEVNULL)
NEW, PREV = C['output_apkg'], C['previous_release_apkg']
def state(col): return (col.db.all('select id,nid,ord,type,queue,due,ivl,factor,reps,lapses,flags,data from cards order by id'),
                        col.db.all('select * from revlog order by id'))
def notes(col): return {g: (f.split('\x1f'), t) for g, f, t in col.db.all('select guid,flds,tags from notes')}
col = fresh(); imp(col, NEW); B = notes(col)
assert col.note_count() == col.card_count() == C['notes'] and all(B[g][0] == [data[g][k] for k in FIELDS] for g in B)
prev = fresh(); imp(prev, PREV); A = notes(prev)
assert set(A) == set(B) and state(prev)[0] == state(col)[0]
assert all(A[g][1] == B[g][1] and A[g][0][:4] + A[g][0][6:] == B[g][0][:4] + B[g][0][6:] for g in A), 'a non-example field changed'
for cid in prev.db.list('select id from cards order by id')[:30]:
    card = prev.get_card(cid); card.start_timer(); prev.sched.answerCard(card, 3)
before = state(prev); imp(prev, NEW)
assert state(prev) == before and before[1] and all(v[0][3:6] == [data[g][k] for k in ENRICH[:3]] for g, v in notes(prev).items())
print(f'PASS milestone {n}: 668 notes/cards; fields = TSV; only examples differ from v0.2.0; studied v0.2.0 upgrade (defaults) keeps cards and review log; {done} pairs, {held} held')
P['milestones_completed'] = [m for m in P['milestones_completed'] if not m.startswith(f'v{tag}:')] + [f'v{tag}: {done} example pairs, APKG built and upgrade-tested']
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if n < C['notes']:
    subprocess.run([sys.executable, 'checkpoint.py', f'{OUT}/Ocean_Ember_N4_v0_3_0_partial_{n}.zip'], check=True)
    shutil.copy(NEW, OUT)
