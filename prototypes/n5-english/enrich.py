"""Rebuild kanji_hanviet.tsv and vocabulary.tsv. Usage: python enrich.py BASE.apkg REFDIR
REFDIR holds thieuchuu.tab, hanviet.csv, JPShinjitaiCharacters.txt (pins in PROJECT_CONTEXT.md)."""
raise SystemExit("Retired in v0.4.0: it would overwrite reviewed Sino-Vietnamese values.")
import ast, csv, os, re, sqlite3, sys, tempfile, unicodedata as U, zipfile, collections
from choices import *
base, ref = sys.argv[1:3]
K = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
def norm(s):
    d = U.normalize('NFD', s.strip().lower()); t = [c for c in d if c in '\u0300\u0301\u0303\u0309\u0323']
    d = U.normalize('NFC', ''.join(c for c in d if c not in t))
    return re.sub(r'^([hklmst])y$', r'\1i', d) + ''.join(t)
def add(m, k, rs):
    for r in rs:
        r = U.normalize('NFC', r.strip().lower())
        if r and r not in m[k]: m[k].append(r)
tc, hv, jp = collections.defaultdict(list), collections.defaultdict(list), {}
for l in open(f'{ref}/thieuchuu.tab', encoding='utf-8'):
    k, _, v = l.partition('\t'); add(tc, k, v.split('<br>')[0].split('|'))
for r in csv.DictReader(open(f'{ref}/hanviet.csv', encoding='utf-8')):
    add(hv, r['char'], ast.literal_eval(r['hanviet']))
for l in open(f'{ref}/JPShinjitaiCharacters.txt', encoding='utf-8'):
    if l.strip() and l[0] != '#': k, v = l.split('\t'); jp[k] = v.split()
default = {t[0]: U.normalize('NFC', t[1:]) for t in DEFAULT.split()}

with tempfile.TemporaryDirectory() as d:
    zipfile.ZipFile(base).extract('collection.anki21', d)
    c = sqlite3.connect(f'{d}/collection.anki21'); rows = c.execute('select guid,flds,tags from notes order by id').fetchall(); c.close()

words = collections.defaultdict(list)
for g, f, _ in rows:
    for ch in K.findall(f.split('\x1f')[0]): words[ch].append(f.split('\x1f')[0])
missing = sorted(set(words) - set(default)); assert not missing, f'no choice for {missing}'
kanji = {}
for ch in sorted(words):
    forms = [ch] + ([] if ch == '机' else jp.get(ch, [])) + (['著'] if ch == '着' else [])   # 机 (desk) is not 機; 着 is a variant of 著
    a, b = [], []
    for x in forms:
        a += [r for r in tc.get(x, []) if r not in a]; b += [r for r in hv.get(x, []) if r not in b]
    chosen = [default[ch]] + [o[ch] for o in OVERRIDE.values() if ch in o]
    src = [n for n, l in (('thieuchuu', a), ('hvpw', b)) if norm(default[ch]) in map(norm, l)]
    for r in chosen[1:]: assert norm(r) in map(norm, a + b), (ch, r, a, b)
    if ch in HOLD: st, note = 'hold', HOLD[ch]
    elif not src: st, note = 'hold', 'chosen reading not found in either source'
    elif ch in CHECK_KANJI: st, note = 'check', CHECK_KANJI[ch]
    elif len(set(map(norm, a + b))) == 1: st, note = 'single_reading', ''
    else: st, note = 'ai_selected', ''
    kanji[ch] = dict(kanji=ch, lookup_forms=''.join(forms), reading=default[ch].upper(),
        word_overrides='; '.join(f'{w}={o[ch].upper()}' for w, o in OVERRIDE.items() if ch in o),
        thieuchuu='|'.join(a), hvpw='|'.join(b), attested_by='+'.join(src), status=st, note=note)

def word(expr):
    parts, notes, hold = [], [], False
    for piece in re.split(r'\s*[;；]\s*', expr):
        out, prev = [], None
        for ch in piece:
            if ch == '々': assert prev; out.append(prev)
            elif K.match(ch):
                k = kanji[ch]; prev = OVERRIDE.get(piece, {}).get(ch, default[ch]).upper(); out.append(prev)
                if k['status'] == 'hold': hold = True
                if k['status'] in ('hold', 'check'): notes.append(f"{ch}: {k['note']}")
        if out: parts.append(' '.join(out))
    if expr in CHECK_WORD: notes.append(CHECK_WORD[expr])
    text = '; '.join(parts)
    if not parts: return '', '', 'kana_only', ''
    if hold: return '', text, 'review_blank', ' / '.join(notes)
    return text, '', 'flagged' if notes else 'filled', ' / '.join(notes)

cols = 'guid expression reading meaning tags sino_vietnamese hv_candidate hv_status hv_note example_ja example_en expression_audio example_audio'.split()
old = {}
if os.path.exists('vocabulary.tsv'):   # keep later enrichment
    old = {r['guid']: r for r in csv.DictReader(open('vocabulary.tsv', encoding='utf-8'), delimiter='\t')}
def dump(path, fields, data):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fields, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(data)
out = []
for g, f, tags in rows:
    e, r, m = f.split('\x1f')[:3]; hvv, cand, st, note = word(e)
    row = dict(zip(cols, [g, e, r, m, tags.strip(), hvv, cand, st, note] + [''] * 4))
    for k in cols[9:]: row[k] = old.get(g, {}).get(k, '')
    out.append(row)
import lock; lock.verify({r['guid']: r for r in out})   # never drop completed sentences
dump('vocabulary.tsv', cols, out)
dump('kanji_hanviet.tsv', list(next(iter(kanji.values()))), kanji.values())
print(collections.Counter(r['hv_status'] for r in out))
print(collections.Counter(k['status'] for k in kanji.values()))
for k in kanji.values():
    if k['status'] == 'hold': print('HOLD', k['kanji'], k['reading'], k['thieuchuu'], k['hvpw'])
