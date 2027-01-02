"""Sino-Vietnamese enrichment for N4, adapted from ref_n5/scripts/enrich.py.
Usage: python enrich_n4.py show BATCH      candidates for Kanji first seen in notes (BATCH-1)*100+1 .. BATCH*100
       python enrich_n4.py apply N         fill notes 1..N from choices_n4/, saving vocabulary.tsv and PROGRESS.json every 25 notes
Readings come from choices_n4/batch_*.py (new Kanji) and N5 (ref_n5/, consistency reference only). A chosen reading that neither
dictionary source lists is an error unless the Kanji or word is in HOLD. Only sino_vietnamese and hv_* columns are written."""
import ast, collections, csv, glob, json, re, sys, unicodedata as U
from common import C, COLS, rows, write_tsv
K = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
SPLIT = re.compile(r'\s*[;；、]\s*')
def read(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
def nfc(s): return U.normalize('NFC', s.strip().lower())
def norm(s):     # ignores tone-mark position (hóa/hoá) and final y/i
    d = U.normalize('NFD', nfc(s)); t = [c for c in d if c in '\u0300\u0301\u0303\u0309\u0323']
    return re.sub(r'^([hklmst])y$', r'\1i', U.normalize('NFC', ''.join(c for c in d if c not in t))) + ''.join(t)
def add(m, k, rs):
    for r in rs:
        if nfc(r) and nfc(r) not in m[k]: m[k].append(nfc(r))
tc, hv, jp = collections.defaultdict(list), collections.defaultdict(list), {}
for l in open('ref_n5/ref/thieuchuu.tab', encoding='utf-8'):
    k, _, v = l.partition('\t'); add(tc, k, v.split('<br>')[0].split('|'))
for r in csv.DictReader(open('ref_n5/ref/hanviet.csv', encoding='utf-8')):
    add(hv, r['char'], ast.literal_eval(r['hanviet']))
for l in open('ref_n5/ref/JPShinjitaiCharacters.txt', encoding='utf-8'):
    if l.strip() and l[0] != '#': k, v = l.split('\t'); jp[k] = v.split()

DEFAULT, OVERRIDE, HOLD, CHECK_KANJI, CHECK_WORD, FORMS, EXTRA = {}, {}, {}, {}, {}, {}, {}
for p in sorted(glob.glob('choices_n4/batch_*.py')):
    ns = {}; exec(open(p, encoding='utf-8').read(), ns)
    for t in ns.get('DEFAULT', '').split(): assert t[0] not in DEFAULT, t; DEFAULT[t[0]] = nfc(t[1:])
    for name, d in (('OVERRIDE', OVERRIDE), ('HOLD', HOLD), ('CHECK_KANJI', CHECK_KANJI), ('CHECK_WORD', CHECK_WORD), ('FORMS', FORMS), ('EXTRA', EXTRA)):
        d.update(ns.get(name, {}))
N5K = {r['kanji']: r for r in read('ref_n5/kanji_hanviet.tsv')}
N5CARD = {'箸': 'trợ'}                  # N5 v0.4.0 changed the card value after the N5 table was written
def forms(ch): return FORMS.get(ch) or ch + ''.join(x for x in jp.get(ch, []) if x != ch)
def cands(ch):
    a, b = [], []
    for x in forms(ch):
        a += [r for r in tc.get(x, []) if r not in a]; b += [r for r in hv.get(x, []) if r not in b]
    return a, b
def attested(ch, r):
    a, b = cands(ch)
    return [n for n, l in (('thieuchuu', a), ('hvpw', b), ('external', [EXTRA.get(ch, '')])) if norm(r) in map(norm, l)]

def kanji_info(ch):
    """(reading, status, note) of a character's default."""
    if ch in N5K and ch not in DEFAULT:
        old = N5K[ch]; r = N5CARD.get(ch, nfc(old['reading']))
        if ch in HOLD or old['status'] == 'hold': return r, 'hold', HOLD.get(ch, old['note'])
        if ch in CHECK_KANJI or old['status'] == 'check': return r, 'check', CHECK_KANJI.get(ch, old['note'])
        return r, 'n5_reused', ''
    assert ch in DEFAULT or ch in HOLD, f'no choice for {ch}'
    r = DEFAULT.get(ch, '')
    if ch in HOLD: return r, 'hold', HOLD[ch]
    assert attested(ch, r), f'{ch}: {r} is not in either source {cands(ch)}'
    if ch in CHECK_KANJI: return r, 'check', CHECK_KANJI[ch]
    a, b = cands(ch)
    return r, ('single_reading' if len(set(map(norm, a + b))) == 1 else 'ai_selected'), ''

def word(row):
    """(card value, candidate, status, note, evidence) for one note. Keys for OVERRIDE/CHECK_WORD/HOLD: 'expr' or 'expr|reading'."""
    e, rd = row['expression'], row['reading']; keys = (f'{e}|{rd}', e)
    pick = lambda d: next((d[k] for k in keys if k in d), None)
    over, parts, notes, ev, hold = pick(OVERRIDE) or {}, [], [], [], False
    for piece in SPLIT.split(e):
        out, prev = [], None
        for ch in piece:
            if ch == '々': assert prev, e; out.append(prev); ev.append(f'々={prev} [repeat]')
            elif K.match(ch):
                default, st, note = kanji_info(ch)
                r = nfc(over.get(ch, default))
                if ch in over:
                    assert not r or attested(ch, r), (e, ch, r, cands(ch))
                    how = 'word override'
                else: how = 'N5' if ch in N5K and ch not in DEFAULT else 'default'
                if st == 'hold': hold = True
                if st in ('hold', 'check') and ch not in over: notes.append(f'{ch}: {note}')
                prev = r.upper(); out.append(prev or '?')
                ev.append(f"{ch}={prev or '?'} [{how}; {'+'.join(attested(ch, r)) or 'unattested'}]")
        if out: parts.append(' '.join(out))
    if not parts: return '', '', 'kana_only', '', ''
    if pick(CHECK_WORD): notes.append(pick(CHECK_WORD))
    if pick(HOLD): hold = True; notes.append(pick(HOLD))
    text = '; '.join(parts); note = ' / '.join(dict.fromkeys(notes)); ev = ', '.join(ev)
    if hold: return '', text, 'review_blank', note, ev
    assert '?' not in text, (e, text)
    return text, '', 'flagged' if notes else 'filled', note, ev

def save(data, done):
    write_tsv('vocabulary.tsv', COLS, data)
    P = json.load(open('PROGRESS.json', encoding='utf-8'))
    guids = [r['guid'] for r in data]
    P['sino_vietnamese'] = dict(processed=done, processed_guids=guids[:done], pending_guids=guids[done:])
    P['coverage']['sino_filled'] = sum(bool(r['sino_vietnamese']) for r in data)
    P['version'] = '0.2.0' if done == len(data) else f'0.2.0-partial-{done}'
    P['next_task'] = f'Sino-Vietnamese from note {done + 1}' if done < len(data) else 'Validate and release v0.2.0, then stop.'
    json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def show(batch):
    data = rows(); lo, hi = (batch - 1) * 100, min(batch * 100, len(data))
    first = {}
    for i, r in enumerate(data):
        for ch in K.findall(r['expression']): first.setdefault(ch, i)
    new = [c for c, i in first.items() if lo <= i < hi and c not in N5K]
    print('NEW KANJI (forms | thieuchuu | hvpw)')
    for c in new:
        a, b = cands(c); f = forms(c)
        print(f"{c}{'(' + f[1:] + ')' if len(f) > 1 else ''} {'/'.join(a)} | {'/'.join(b)}")
    print('WORDS (kanji notes; [N5 defaults] for reused Kanji, _ for new)')
    out = []
    for i in range(lo, hi):
        r = data[i]
        if K.search(r['expression']):
            d = ' '.join((nfc(N5K[c]['reading']) if c in N5K else '_') for c in K.findall(r['expression']))
            out.append(f"{i + 1} {r['expression']} {r['reading']} ={r['meaning'][:40]}= [{d}]")
    print('\n'.join(out))

if __name__ == '__main__':
    cmd, n = sys.argv[1], int(sys.argv[2])
    if cmd == 'show': show(n); sys.exit()
    data = rows(); n = min(n, len(data))
    for i, r in enumerate(data[:n]):
        value, cand, st, note, _ = word(r)
        r.update(sino_vietnamese=value, hv_candidate=cand, hv_status=st, hv_note=note)
        if (i + 1) % 25 == 0 or i + 1 == n: save(data, i + 1)
    ev, chars = [], {}
    for i, r in enumerate(data[:n]):
        value, cand, st, note, e = word(r)
        ev.append(dict(no=i + 1, guid=r['guid'], expression=r['expression'], reading=r['reading'], sino_vietnamese=value, candidate=cand,
                       status=st, evidence=e, note=note))
        for ch in K.findall(r['expression']): chars.setdefault(ch, []).append(r['expression'])
    write_tsv('reading_decisions.tsv', list(ev[0]), ev)
    table = []
    for ch, words in chars.items():
        rd, st, note = kanji_info(ch); a, b = cands(ch)
        over = '; '.join(f"{w}={o[ch].upper() or '?'}" for w, o in OVERRIDE.items() if ch in o)
        table.append(dict(kanji=ch, lookup_forms=forms(ch), reading=rd.upper(), word_overrides=over, thieuchuu='|'.join(a), hvpw='|'.join(b),
                          attested_by='+'.join(attested(ch, rd)) if rd else '', status=st, origin='N5' if ch in N5K and ch not in DEFAULT else 'N4',
                          in_n5='yes' if ch in N5K else 'no', note=note, words=' '.join(words)))
    write_tsv('kanji_hanviet.tsv', list(table[0]), table)
    c = collections.Counter(r['status'] for r in ev)
    print('applied', n, dict(c), 'kanji', len(table), collections.Counter(t['status'] for t in table))
