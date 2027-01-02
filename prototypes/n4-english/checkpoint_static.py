"""Save the self-contained checkpoint ZIP. Usage: python checkpoint.py OUT.zip"""
import json, os, sys, zipfile
import lock
from common import *
data = rows(); lock.verify({r['guid']: r for r in data}); assert len(data) == C['notes']
out = sys.argv[1]
ex = json.load(open('PROGRESS.json', encoding='utf-8'))['examples']
n, held = len(ex['processed_guids']), len(ex.get('held_guids', []))
if False:   # HANDOFF.md is written by milestone_sqlite.py
    open('HANDOFF.md', 'w', encoding='utf-8').write(f'''# Handoff: N4 v0.3.0 examples in progress

{n} example pairs done, {held} held, {len(ex['pending_guids'])} pending (of {C['notes']}). Latest APKG here: {C['output_apkg']} (partial). v0.2.0 is the last release.
Read PROJECT_CONTEXT.md first. Do not redo or edit locked sentences.
Next: `pip install anki==26.11`; take the next 25 `examples.pending_guids` from PROGRESS.json (rows in vocabulary.tsv);
write examples/batch{len([f for f in os.listdir('examples') if f.startswith('batch')]) + 1:02d}.txt as `expression|japanese|english[|observation]` (or `expression|HOLD|reason`);
`python apply_examples.py <file>`. Every 100 notes: `python milestone.py` (builds, tests the upgrade, saves the ZIP and APKG).
At {C['notes']}: run validate.py and render.py, write validation-report-n4-v0.3.0.md, then stop.
''')
with zipfile.ZipFile(out + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk('.'):
        dirs[:] = sorted(x for x in dirs if x not in ('__pycache__', 'tts_assets'))
        for f in sorted(files):
            if f == 'rebuild.apkg' or f.endswith('.tmp'): continue
            z.write(os.path.join(d, f), os.path.normpath(os.path.join(C['checkpoint_name'], d, f)),
                    zipfile.ZIP_STORED if f.endswith(('.mp3', '.apkg', '.png')) else None)
with zipfile.ZipFile(out + '.tmp') as z: assert z.testzip() is None
os.replace(out + '.tmp', out); print('saved', out)
