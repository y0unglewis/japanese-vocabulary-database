"""v0.6.0 progress checkpoint: verify vocabulary and sentence audio, update records, save a self-contained ZIP.
Usage: python checkpoint.py [ZIP]"""
import csv, json, os, sys, zipfile
import lock, gen_audio as G, gen_sentences as S
from checks import marked, on_target
rows = G.notes(); lock.verify({r['guid']: r for r in rows})
def read(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
base = read('base/vocabulary-v0.3.0.tsv')
for c in read('corrections.tsv'):
    r = base[int(c['no']) - 1]; assert r['guid'] == c['guid'] and r[c['field']] == c['old'], c; r[c['field']] = c['new']
assert base == [dict(r, expression_audio='', example_audio='') for r in rows], 'accepted vocabulary content changed'
for r in rows: assert marked(r['example_ja']) and marked(r['example_en']) and on_target(r), r['expression']
voc = G.load_manifest(); assert len(voc) == 718 and all(G.valid(m) for m in voc.values()), 'vocabulary audio changed or missing'
ovr = S.overrides(); man = S.load_manifest(); ok = [m for m in man.values() if S.valid(m)]
assert len(ok) == len(man) == len({m['filename'] for m in man.values()}), 'sentence manifest and files differ'
for r in rows:
    if r['guid'] in man: assert man[r['guid']]['filename'] == S.filename(r, S.synthesis_text(r, ovr)), r['expression']
P = json.load(open('PROGRESS.json', encoding='utf-8'))
E = P.setdefault('example_audio', {}); E.update(generated=len(ok), total=718, embedded=sum(bool(r['example_audio']) for r in rows), overrides=sum(map(len, ovr.values())))
if not E.get('released'):
    P['version'] = '0.6.0-partial'
    P['next_task'] = (f'Sentence audio {len(ok)}/718: run gen_sentences.py (finished files are reused)' if len(ok) < 718 else
                      'Sentence audio 718/718: gen_sentences.py --finalize, then release.sh and validation')
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open('HANDOFF.md', 'w', encoding='utf-8').write(f'''# Handoff: N5 v0.6.0 example-sentence audio

State: sentence audio {len(ok)}/718, {E['embedded']} referenced in vocabulary.tsv. Vocabulary audio 718/718 (frozen). Next: {P['next_task']}
Voice: {G.VOICE} ({G.ENGINE}). Credit required when sharing: VOICEVOX:四国めたん

## Workflow (Linux or Windows, x64)
1. `python setup_tts.py`  2. `python gen_sentences.py` (resumes)  3. `python gen_sentences.py --finalize`
4. `pip install anki==26.11`, then `bash release.sh ocean-and-ember-jlpt-n5-v0.6.0.apkg`
Readings: sentence_readings.tsv (reviewed by the AI from engine output), fixes in sentence_overrides.tsv (synthesis only).
Do not edit accepted vocabulary or example content. No N4, no redesign. Not done: human listening check.
''')
if len(sys.argv) > 1:
    out = sys.argv[1]
    with zipfile.ZipFile(out + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk('.'):
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'tts_assets')]
            for f in files:
                z.write(os.path.join(d, f), os.path.join('Ocean_Ember_N5_Checkpoint', d, f), zipfile.ZIP_STORED if f.endswith(('.mp3', '.apkg')) else None)
    with zipfile.ZipFile(out + '.tmp') as z: assert z.testzip() is None
    os.replace(out + '.tmp', out)
print(f"ok: sentence audio {len(ok)}/718, vocabulary 718/718")
