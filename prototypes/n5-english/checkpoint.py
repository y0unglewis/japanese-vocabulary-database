"""Integrity check, refresh PROGRESS.json / HANDOFF.md, save a self-contained ZIP. Usage: python checkpoint.py [ZIP]"""
import csv, json, os, sys, zipfile
import lock
from checks import marked, on_target
import gen_audio as G
def read(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
base, rows = read('base/vocabulary-v0.3.0.tsv'), read('vocabulary.tsv')
assert len(rows) == 718
for c in read('corrections.tsv'):
    r = base[int(c['no']) - 1]; assert r['guid'] == c['guid'] and r[c['field']] == c['old'], c; r[c['field']] = c['new']
assert base == [dict(r, expression_audio='') for r in rows], 'accepted vocabulary content changed'
lock.verify({r['guid']: r for r in rows})
for r in rows: assert marked(r['example_ja']) and marked(r['example_en']) and on_target(r), r['expression']
man = G.load_manifest(); ok = [m for m in man.values() if G.valid(m)]
assert len(ok) == sum(m['status'] == 'ok' for m in man.values()), 'manifest says ok but the file is missing or different'
assert len({m['filename'] for m in ok}) == len(ok)
for r in rows: assert r['expression_audio'] in ('', f"[sound:{man.get(r['guid'], {}).get('filename')}]")
P = json.load(open('PROGRESS.json', encoding='utf-8'))
A = P.setdefault('audio', {}); A.update(engine=G.ENGINE, voice=G.VOICE, generated=len(ok), total=718,
                                        embedded=sum(bool(r['expression_audio']) for r in rows))
done = A.get('released')
if not done:
    P['version'] = '0.5.0-partial'; P['next_task'] = f'Audio: {len(ok)}/718 generated; run gen_audio.py (finished files are reused)'
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open('HANDOFF.md', 'w', encoding='utf-8').write(f'''# Handoff: N5 v0.5.0 vocabulary audio

State: {len(ok)}/718 audio files generated, {A['embedded']} referenced in vocabulary.tsv. Next: {P['next_task']}
Voice: {G.VOICE} ({G.ENGINE}). Credit required when sharing: VOICEVOX:四国めたん

## Workflow (Windows or Linux, x64)
1. `python setup_tts.py`  2. `python gen_audio.py` (resumes)  3. `python gen_audio.py --finalize`
4. `pip install anki==26.11`, then `bash release.sh ocean-and-ember-jlpt-n5-v0.5.0.apkg`
   (on Windows without bash, run the python commands inside release.sh one by one).
Linguistic content is accepted: do not edit it (checkpoint.py enforces this). No example-sentence audio, no N4, no redesign.
Open: 3 Sino-Vietnamese review items (review_queue.tsv); a human listening check (see validation-report.md).
''')
if len(sys.argv) > 1:
    out = sys.argv[1]
    with zipfile.ZipFile(out + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk('.'):
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'tts_assets')]
            for f in files:
                z.write(os.path.join(d, f), os.path.join('Ocean_Ember_N5_Checkpoint', d, f),
                        zipfile.ZIP_STORED if f.endswith(('.mp3', '.apkg')) else None)
    with zipfile.ZipFile(out + '.tmp') as z: assert z.testzip() is None
    os.replace(out + '.tmp', out)
print(f"ok: audio {len(ok)}/718, embedded {A['embedded']}")
