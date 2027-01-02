"""Generate one MP3 per note with VOICEVOX:四国めたん. Resumable: a valid finished file is never regenerated.
Usage: python gen_audio.py [--limit N] [--only 1,58,...]     python gen_audio.py --finalize   (fills expression_audio)
Every file is checked by phonemes: the engine's morae must equal the verified reading, otherwise the next input is tried."""
import argparse, csv, hashlib, io, os, re, sys, wave
import setup_tts
from common import C
ENGINE, VOICE, STYLE = 'VOICEVOX core 0.17.2 / 0.vvm 0.17.1', '四国めたん ノーマル', 2
SPEED, RATE, KBPS, GAP, RMS_DB, PEAK_DB = 0.95, 24000, 48, 0.35, -20.0, -1.5
MAN, AUDIO = 'audio_manifest.tsv', 'audio'
COLS = 'no guid expression reading synthesis_text phonemes method filename engine voice duration_s bytes sha256 status'.split()
SPOKEN = {'では': 'デワ', 'それでは': 'ソレデワ', 'こんにちは': 'コンニチワ', 'こんばんは': 'コンバンワ', 'または': 'マタワ'}   # は read as wa
RELEVEL = {}                                   # guid: total level() passes (add quiet N4 notes here)
def variants(s):
    out = []
    for x in re.split('[;；、]', re.sub(r'[(（][^)）]*[)）]', '', s)):
        x = x.replace('～', '').replace('〜', '').strip()
        if x and x not in out: out.append(x)
    return out
OVERRIDES = {r['guid']: r for r in csv.DictReader(open('audio_overrides.tsv', encoding='utf-8'), delimiter='\t')} if os.path.exists('audio_overrides.tsv') else {}
def kata(s): return ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in s)
VOWEL = {c: v for v, row in zip('アイウエオ', ('アァカガサザタダナハバパマャヤラワヮ', 'イィキギシジチヂニヒビピミリ',
         'ウゥクグスズツヅッヌフブプムュユルヴ', 'エェケゲセゼテデネヘベペメレ', 'オォコゴソゾトドノホボポモョヨロヲ')) for c in row}
def norm(s):
    """Spelling-independent pronunciation: long vowels written out, おう=オオ, えい=エエ, ぢ/づ/を merged with ジ/ズ/オ."""
    out = ''
    for c in kata(s).translate(str.maketrans('ヂヅヲ', 'ジズオ')):
        p = VOWEL.get(out[-1:], '')
        out += p if c == 'ー' and p else 'オ' if c == 'ウ' and p == 'オ' else 'エ' if c == 'イ' and p == 'エ' else c
    return out
def morae(q): return ''.join(m.text for p in q.accent_phrases for m in p.moras)
def notes():
    return list(csv.DictReader(open('vocabulary.tsv', encoding='utf-8'), delimiter='\t'))
def load_manifest():
    if not os.path.exists(MAN): return {}
    return {r['guid']: r for r in csv.DictReader(open(MAN, encoding='utf-8'), delimiter='\t')}
def save_manifest(man):
    with open(MAN + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, COLS, delimiter='\t', lineterminator='\n'); w.writeheader()
        w.writerows(sorted(man.values(), key=lambda r: int(r['no'])))
    os.replace(MAN + '.tmp', MAN)
def filename(r):
    key = '\x1f'.join([r['guid'], r['expression'], r['reading'], ENGINE, VOICE, str((SPEED, RATE, KBPS, GAP, RMS_DB, PEAK_DB))]
                    + ([f"level x{RELEVEL[r['guid']]}"] if r['guid'] in RELEVEL else [])
                    + ([OVERRIDES[r['guid']]['say']] if r['guid'] in OVERRIDES else []))
    return C['audio_prefix'] + hashlib.sha256(key.encode()).hexdigest()[:24] + '.mp3'
def valid(m):
    p = os.path.join(AUDIO, m['filename'])
    return m['status'] == 'ok' and os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == m['sha256']
class Engine:
    def __init__(self):
        from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
        d = setup_tts.DIR; ort = os.path.join(d, setup_tts.ORT[0][:-4], 'lib')
        lib = 'voicevox_onnxruntime.dll' if sys.platform == 'win32' else 'libvoicevox_onnxruntime.so.1.17.3'
        self.s = Synthesizer(Onnxruntime.load_once(filename=os.path.join(ort, lib)), OpenJtalk(os.path.join(d, 'open_jtalk_dic_utf_8-1.11')))
        with VoiceModelFile.open(os.path.join(d, '0.vvm')) as m: self.s.load_voice_model(m)
    def query(self, spellings, reading):
        """Return (audio query, input used, method) whose morae match the verified reading."""
        target = norm(SPOKEN.get(reading, reading)); tried = None
        for method, text in [('expression', x) for x in spellings] + [('reading', reading), ('katakana', kata(reading))]:
            q = self.s.create_audio_query(text, STYLE)
            if norm(morae(q)) == target and all(p.pause_mora is None for p in q.accent_phrases): return q, text, method
            if tried is None and len(q.accent_phrases) == 1 and len(q.accent_phrases[0].moras) > 0: tried = q.accent_phrases[0]
        q = self.s.create_audio_query_from_kana(target + "'", STYLE)          # flat accent
        assert norm(morae(q)) == target, f'cannot voice {reading}: {morae(q)}'
        return q, target + "'", 'forced-kana'
    def pcm(self, q):
        import numpy as np
        q.speed_scale, q.output_sampling_rate, q.output_stereo = SPEED, RATE, False
        with wave.open(io.BytesIO(self.s.synthesis(q, STYLE))) as w:
            assert w.getframerate() == RATE and w.getnchannels() == 1
            return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768
def level(x):
    import numpy as np
    loud = x[np.abs(x) > 10 ** (-45 / 20)]
    assert len(loud) > RATE * 0.03, 'silent audio'
    return x * min(10 ** (RMS_DB / 20) / np.sqrt(np.mean(loud ** 2)), 10 ** (PEAK_DB / 20) / np.abs(x).max())
def mp3(x):
    import lameenc, numpy as np
    e = lameenc.Encoder(); e.set_bit_rate(KBPS); e.set_in_sample_rate(RATE); e.set_channels(1); e.set_quality(2); e.silence()
    return bytes(e.encode(np.round(x * 32767).astype('<i2').tobytes()) + e.flush())
def one(engine, no, r):
    import numpy as np
    readings, spellings = variants(r['reading']), variants(r['expression'])
    if r['guid'] in OVERRIDES: readings = spellings = OVERRIDES[r['guid']]['say'].split('|')
    assert readings, r['expression']
    parts, used, said, methods = [], [], [], []
    for i, rd in enumerate(readings):
        pref = [spellings[i]] if len(spellings) == len(readings) else spellings
        q, text, method = engine.query(pref, rd)
        x = engine.pcm(q)
        for _ in range(RELEVEL.get(r['guid'], 1)): x = level(x)
        parts.append(x); used.append(text); said.append(morae(q)); methods.append(method)
    x = parts[0]
    for p in parts[1:]: x = np.concatenate([x, np.zeros(int(RATE * GAP)), p])
    data = mp3(x); name = filename(r)
    with open(os.path.join(AUDIO, name + '.tmp'), 'wb') as fh: fh.write(data)
    os.replace(os.path.join(AUDIO, name + '.tmp'), os.path.join(AUDIO, name))
    return dict(zip(COLS, [no, r['guid'], r['expression'], r['reading'], ' / '.join(used), ' / '.join(said), ' / '.join(methods),
                           name, ENGINE, VOICE, f'{len(x) / RATE:.2f}', len(data), hashlib.sha256(data).hexdigest(), 'ok']))
def finalize(rows, man):
    assert len(man) == len(rows) and all(valid(man[r['guid']]) and man[r['guid']]['filename'] == filename(r) for r in rows), 'audio incomplete'
    assert len({m['filename'] for m in man.values()}) == len(rows)
    for r in rows: r['expression_audio'] = f"[sound:{man[r['guid']]['filename']}]"
    with open('vocabulary.tsv.tmp', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    os.replace('vocabulary.tsv.tmp', 'vocabulary.tsv'); print('expression_audio filled for', len(rows), 'notes')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int, default=C['notes']); ap.add_argument('--only'); ap.add_argument('--finalize', action='store_true')
    a = ap.parse_args(); rows = notes(); man = load_manifest(); os.makedirs(AUDIO, exist_ok=True)
    if a.finalize: finalize(rows, man); sys.exit()
    picks = [int(x) for x in a.only.split(',')] if a.only else range(1, min(a.limit, len(rows)) + 1)
    engine, new, failed = None, 0, 0
    for no in picks:
        r = rows[no - 1]; m = man.get(r['guid'])
        if m and m['filename'] == filename(r) and valid(m): continue
        engine = engine or Engine()
        try: man[r['guid']] = one(engine, no, r); new += 1
        except Exception as e:
            man[r['guid']] = dict(dict.fromkeys(COLS, ''), no=no, guid=r['guid'], expression=r['expression'], reading=r['reading'], status=f'failed: {e}'); failed += 1
        save_manifest(man)            # after every note, so at most one is ever lost
        if new and new % 25 == 0: print('saved', sum(x['status'] == 'ok' for x in man.values()), flush=True)
    print(f"new {new}, failed {failed}, total ok {sum(x['status'] == 'ok' for x in man.values())}/{C['notes']}")
