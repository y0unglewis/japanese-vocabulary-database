"""One MP3 per example sentence, same voice as the vocabulary audio. Resumable: a valid finished file is never regenerated.
Usage: python gen_sentences.py --readings          (engine readings for review, no synthesis)
       python gen_sentences.py [--upto N | --only 1,2]
       python gen_sentences.py --finalize          (fills example_audio with a manual-play <audio> element)
sentence_overrides.tsv replaces text for synthesis only; card text is never changed."""
import argparse, csv, hashlib, html, os, re, sys
import gen_audio as G
from common import C
MAN, AUDIO, OVR, READ = 'sentence_manifest.tsv', 'audio_sentences', 'sentence_overrides.tsv', 'sentence_readings.tsv'
PASSES = 3     # repeat the gated leveling until it settles (see RELEVEL in gen_audio.py)
COLS = 'no guid expression sentence synthesis_text phonemes filename engine voice duration_s bytes sha256 status'.split()
def read(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)) if os.path.exists(p) else []
def write(p, cols, rows):
    with open(p + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, cols, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE); w.writeheader(); w.writerows(rows)
    os.replace(p + '.tmp', p)
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
def overrides():
    out = {}
    for o in read(OVR): out.setdefault(o['guid'], []).append(o)
    return out
def synthesis_text(r, ovr):
    t = plain(r['example_ja'])
    for o in ovr.get(r['guid'], []):
        assert t.count(o['find']) == 1, (r['guid'], o['find'], t); t = t.replace(o['find'], o['replace'])
    return t
def kana(q):
    return ' '.join(''.join(m.text for m in p.moras) + ('、' if p.pause_mora else '') for p in q.accent_phrases)
def filename(r, text):
    key = '\x1f'.join([r['guid'], plain(r['example_ja']), text, G.ENGINE, G.VOICE,
                       str((G.SPEED, G.RATE, G.KBPS, G.RMS_DB, G.PEAK_DB, PASSES))])
    return C['sentence_audio_prefix'] + hashlib.sha256(key.encode()).hexdigest()[:24] + '.mp3'
def tag(name): return f'<audio controls preload="none" style="display:block;margin:.6em auto 0;max-width:100%" src="{name}"></audio>'
def load_manifest(): return {m['guid']: m for m in read(MAN)}
def save_manifest(man): write(MAN, COLS, sorted(man.values(), key=lambda m: int(m['no'])))
def valid(m):
    p = os.path.join(AUDIO, m['filename'])
    return m['status'] == 'ok' and os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == m['sha256']
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--upto', type=int, default=C['notes']); ap.add_argument('--only')
    ap.add_argument('--readings', action='store_true'); ap.add_argument('--finalize', action='store_true')
    a = ap.parse_args(); rows = G.notes(); ovr = overrides(); man = load_manifest(); os.makedirs(AUDIO, exist_ok=True)
    if a.finalize:
        assert len(man) == len(rows) and all(valid(man[r['guid']]) and man[r['guid']]['filename'] == filename(r, synthesis_text(r, ovr)) for r in rows)
        for r in rows: r['example_audio'] = tag(man[r['guid']]['filename'])
        # vocabulary.tsv keeps gen_audio's writer settings
        with open('vocabulary.tsv.tmp', 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, list(rows[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
        os.replace('vocabulary.tsv.tmp', 'vocabulary.tsv'); print('example_audio filled for', len(rows), 'notes'); sys.exit()
    engine = G.Engine()
    if a.readings:
        out = []
        for no, r in enumerate(rows, 1):
            t = synthesis_text(r, ovr)
            out.append(dict(no=no, guid=r['guid'], sentence=plain(r['example_ja']), synthesis_text=t,
                            reading=kana(engine.s.create_audio_query(t, G.STYLE))))
        write(READ, ['no', 'guid', 'sentence', 'synthesis_text', 'reading'], out); print('readings', len(out)); sys.exit()
    reviewed = {x['guid']: x for x in read(READ)}
    picks = [int(x) for x in a.only.split(',')] if a.only else range(1, a.upto + 1)
    new = 0
    for no in picks:
        r = rows[no - 1]; text = synthesis_text(r, ovr); name = filename(r, text); m = man.get(r['guid'])
        if m and m['filename'] == name and valid(m): continue
        q = engine.s.create_audio_query(text, G.STYLE); said = kana(q)
        assert said == reviewed[r['guid']]['reading'] and text == reviewed[r['guid']]['synthesis_text'], (no, 'differs from reviewed reading', said)
        x = engine.pcm(q)
        for _ in range(PASSES): x = G.level(x)
        data = G.mp3(x)
        with open(os.path.join(AUDIO, name + '.tmp'), 'wb') as fh: fh.write(data)
        os.replace(os.path.join(AUDIO, name + '.tmp'), os.path.join(AUDIO, name))
        man[r['guid']] = dict(zip(COLS, [no, r['guid'], r['expression'], plain(r['example_ja']), text, said, name, G.ENGINE, G.VOICE,
                                         f'{len(x) / G.RATE:.2f}', len(data), hashlib.sha256(data).hexdigest(), 'ok']))
        save_manifest(man); new += 1          # manifest saved after every sentence
        if new % 25 == 0: print('saved', len(man), flush=True)
    print(f'new {new}, total {len(man)}/{len(rows)}')
