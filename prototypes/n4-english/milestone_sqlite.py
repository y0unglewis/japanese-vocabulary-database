"""milestone.py without Anki: build, static checks, checkpoint ZIP, copy APKG to outputs. Usage: python milestone_sqlite.py"""
import json, os, shutil, subprocess, sys, time
from common import C
OUT = '/mnt/user-data/outputs'; os.makedirs(OUT, exist_ok=True)
BASE = 'ocean-and-ember-jlpt-n4-v0.3.0-partial-100.apkg'
P = json.load(open('PROGRESS.json', encoding='utf-8')); ex = P['examples']
done, held = len(ex['processed_guids']), len(ex.get('held_guids', [])); n = done + held
tag = '0.3.0' if n == C['notes'] else f'0.3.0-partial-{n}'
prev = C['output_apkg']
C.update(version=tag, output_apkg=f'ocean-and-ember-jlpt-n4-v{tag}.apkg', build_mod=max(C['build_mod'] + 1, int(time.time())))
assert C['output_apkg'] != prev
subprocess.run([sys.executable, 'build_sqlite.py', prev, C['output_apkg'], str(C['build_mod'])], check=True)
json.dump(C, open('config.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
log = subprocess.run([sys.executable, 'validate_sqlite.py', C['output_apkg']], capture_output=True, text=True)
open('test_results_static.txt', 'w', encoding='utf-8').write(log.stdout + log.stderr)
print(log.stdout[-200:], log.stderr[-2000:]); assert log.returncode == 0, log.stdout
if prev != BASE: os.remove(prev)
P['milestones_completed'] = [m for m in P['milestones_completed'] if not m.startswith(f'v{tag}:')] + [f'v{tag}: {done} example pairs, APKG built, static checks only (no Anki)']
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if n < C['notes']:
    nxt = len([f for f in os.listdir('examples') if f.startswith('batch')]) + 1
    open('HANDOFF.md', 'w', encoding='utf-8').write(f'''# Handoff: N4 v0.3.0 examples in progress

{done} example pairs done, {held} held, {len(ex['pending_guids'])} pending (of {C['notes']}). Latest APKG here: {C['output_apkg']} (partial). v0.2.0 is the last release.
Read PROJECT_CONTEXT.md first. Do not redo or edit locked sentences.
Next: take the next 25 `examples.pending_guids` from PROGRESS.json; write examples/batch{nxt:02d}.txt as
`expression|japanese|english[|observation]` (or `expression|HOLD|reason`); `python apply_examples.py <file>`.
Every 100 notes: `python milestone_sqlite.py` (stdlib build + static checks) if anki is missing, else `python milestone.py`.
Builds since partial-100 have had static checks only: run validate.py and render.py once anki 26.11 is available.
At {C['notes']}: write validation-report-n4-v0.3.0.md, then stop.
Keep {BASE} in this folder: validate_sqlite.py compares against it.
''')
    zipname = f'{OUT}/Ocean_Ember_N4_v0_3_0_partial_{n}.zip'
    subprocess.run([sys.executable, 'checkpoint_static.py', zipname], check=True)
    shutil.copy(C['output_apkg'], OUT)
