"""Release tests with Anki's own backend (pip install anki==26.11). Usage: python validate.py [APKG]
These are backend tests on throwaway collections; they are not Anki Desktop or AnkiDroid app tests."""
import hashlib, json, os, re, sqlite3, sys, tempfile, time, zipfile
from common import *
from anki.collection import Collection, ExportAnkiPackageOptions, DeckIdLimit
NEW = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else C['output_apkg'])
SRC, N5 = os.path.abspath(C['source_apkg']), os.path.abspath(C['n5_reference_apkg'])
N5DECK = 'Open Anki JLPT N5 Deck'
results = []
def check(name, ok, detail=''):
    results.append(bool(ok)); print('PASS' if ok else 'FAIL', name, detail if detail != '' else '')
def info(*a): print('INFO', *a)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def reopen(col):
    p = col.path; col.close(); return Collection(p)          # drop Python-side caches after imports
def load(col, path, **kw):
    log = imp(col, path, **kw).log
    return reopen(col), dict(new=len(log.new), updated=len(log.updated), duplicate=len(log.duplicate), conflicting=len(log.conflicting))
def start(*steps):
    col = fresh()
    for p, kw in steps: col, _ = load(col, p, **kw)
    return col
ALWAYS = dict(merge=True, notes=1, types=1)
CARDS = 'select id,nid,did,ord,type,queue,due,ivl,factor,reps,lapses,left,odue,odid,flags,data,mod,usn from cards'
def cards(col, where='', *a): return {r[0]: r for r in col.db.all(CARDS + ' ' + where, *a)}
def revlog(col): return col.db.all('select * from revlog order by id')
def notes(col): return {g: (f.split('\x1f'), t.strip(), mod, mid, nid) for g, f, t, mod, mid, nid in col.db.all('select guid,flds,tags,mod,mid,id from notes')}
def types(col): return [m for m in col.models.all() if m['name'].startswith(('Ocean', 'Open Anki'))]
def used(col): return [(m['name'], len(m['flds']), len(m['tmpls']), col.models.use_count(m)) for m in types(col) if col.models.use_count(m)]
def scm(col): return col.db.scalar('select scm from col')
def visible(h): return re.sub(r'\s+', ' ', re.sub(r'<style>.*?</style>|<[^>]+>', ' ', h, flags=re.S)).strip()

data = {r['guid']: r for r in rows()}
import lock; lock.verify(data)
import csv
FIX = {}                  # (guid, field) -> value after all logged corrections
for c in csv.DictReader(open('corrections.tsv', encoding='utf-8'), delimiter='\t'): FIX[c['guid'], c['field']] = c['new_value']
def corrected(g, f):      # source lexical fields with the logged corrections applied
    return [FIX.get((g, k), v) for k, v in zip(LEXICAL, f[:3])]
REF = json.load(open('templates/notetype.json', encoding='utf-8'))
def same_type(nt): return {k: v for k, v in nt.items() if k not in ('usn', 'did')} == {k: v for k, v in REF.items() if k not in ('usn', 'did')}

AUDIO = {f: sha(os.path.join('audio', f)) for f in os.listdir('audio') if f.endswith('.mp3')}
def n4_media(col): return {f: sha(os.path.join(col.media.dir(), f)) for f in os.listdir(col.media.dir()) if f.startswith(C['audio_prefix'])}
print('--- source and package')
check('source APKG SHA-256 as recorded', sha(SRC) == C['source_sha256'])
check('N5 reference SHA-256 as recorded', sha(N5) == C['n5_reference_sha256'])
for label, path, member in (('source', SRC, 'collection.anki2'), ('output', NEW, 'collection.anki21')):
    z = zipfile.ZipFile(path); d = tempfile.mkdtemp(); z.extract(member, d); db = sqlite3.connect(os.path.join(d, member))
    check(f'{label}: ZIP CRC and SQLite integrity_check', z.testzip() is None and db.execute('pragma integrity_check').fetchone()[0] == 'ok')
    if label == 'output':
        m = json.loads(z.read('media')); check('output: 668 media files, each equal to audio/, no review log', len(m) == 668 and set(m.values()) == set(AUDIO) and all(hashlib.sha256(z.read(k)).hexdigest() == AUDIO[v] for k, v in m.items()) and db.execute('select count(*) from revlog').fetchone()[0] == 0)
    db.close()
src = start((SRC, {})); S = notes(src)
check('source: 668 notes, 1336 cards, 668 per direction', src.note_count() == C['notes'] and src.card_count() == C['source_cards']
      and src.db.all('select ord,count() from cards group by ord') == [[0, 668], [1, 668]])
SRCID = set(map(tuple, src.db.all('select c.id,c.nid,n.guid from cards c join notes n on n.id=c.nid where c.ord=0')))

print('--- clean import')
col = start((NEW, {})); B = notes(col)
check('668 notes and 668 cards, all ord 0', col.note_count() == col.card_count() == C['notes'] and col.db.list('select distinct ord from cards') == [0])
check('GUIDs identical to source and TSV', set(B) == set(S) == set(data))
check('recognition card IDs and note IDs identical to source', set(map(tuple, col.db.all('select c.id,c.nid,n.guid from cards c join notes n on n.id=c.nid'))) == SRCID)
check('expression, reading, meaning equal source plus logged corrections; tags identical', all(B[g][0][:3] == corrected(g, S[g][0]) and B[g][1] == S[g][1] for g in S))
check('all eight fields equal vocabulary.tsv', all(B[g][0] == [data[g][k] for k in FIELDS] for g in B))
nt = col.models.get(C['note_type_id'])
check('note type identical to accepted N5 v0.6.0 (name, ID, mtime, field IDs, template, CSS)', same_type(nt))
refs = {t.lstrip('#^/').split(':')[-1].strip() for side in ('qfmt', 'afmt') for t in re.findall(r'\{\{([^}]+)\}\}', nt['tmpls'][0][side])}
check('template field references all exist (case-sensitive)', refs == set(FIELDS), sorted(refs ^ set(FIELDS)))
bad = []
for cid in col.db.list('select id from cards'):
    card = col.get_card(cid); n = card.note(); q, a = card.question(), card.answer()
    av = card.answer_av_tags()
    ok = (visible(q) == n['expression'] and not card.question_av_tags()
          and n['expression'] in a and n['meaning'] in a and (not n['reading'] or n['reading'] in a)
          and len(av) == 1 and '[sound:%s]' % getattr(av[0], 'filename', None) == n['expression_audio'] and '[anki:tts' not in a
          and all(s not in q + a for s in ('{{', 'there is no field'))
          and ('class="example"' in a) == bool(n['example_ja']) and 'class="audio"' in a and '<audio' not in a and not n['example_audio']
          and ('class="sino"' in a) == bool(n['sino_vietnamese']) and n['sino_vietnamese'] in a and 'class="sino"' not in q)
    if not ok: bad.append(n['expression'])
check('668 cards render: front is the expression only and silent; back has reading/meaning, Sino-Vietnamese only when filled, exactly one embedded clip and no device TTS', not bad, bad[:5])
m = col.media.check(); check('Anki Check Media: nothing missing or unused; all 668 clips present', not m.missing and not m.unused and n4_media(col) == AUDIO, (len(m.missing), len(m.unused)))
check('no empty cards', not col.get_empty_cards().notes)
check('Anki Check Database OK', col.fix_integrity()[1])
before = (notes(col), cards(col))
col, log = load(col, NEW)
check('repeated import adds and changes nothing, no duplicate media', (notes(col), cards(col)) == before and log['new'] == log['updated'] == 0 and n4_media(col) == AUDIO and len(os.listdir(col.media.dir())) == 668, log)
note = col.get_note(col.db.scalar('select id from notes order by id'))
note['sino_vietnamese'], note['example_ja'], note['example_en'] = 'THỬ', '<u>x</u>', '<u>y</u>'
note['expression_audio'], note['example_audio'] = '[sound:a.mp3]', '<audio controls src="b.mp3"></audio>'
col.update_note(note); card = note.cards()[0]
check('filled enrichment fields show on the back only (in-memory test)', all(s in card.answer() for s in ('THỬ', 'class="example"', '<u>x</u>', '<u>y</u>', '<audio'))
      and len(card.answer_av_tags()) == 1 and visible(card.question()) == note['expression'])

def study(col):
    col.set_config('fsrs', True)
    for deck in (C['deck_name'], N5DECK):
        ids = col.db.list('select c.id from cards c join decks d on d.id=c.did where d.name=? order by c.id', deck)
        for i, cid in enumerate(ids[:50] + ids[-10:]):
            card = col.get_card(cid); card.start_timer(); col.sched.answerCard(card, i % 4 + 1)
        if ids:
            col.sched.set_due_date(ids[:20], '3-30')
            for cid in ids[:8]:
                card = col.get_card(cid); card.start_timer(); col.sched.answerCard(card, 3)
            col.sched.suspend_cards(ids[50:54]); col.set_user_flag_for_cards(2, ids[54:58])
    time.sleep(1.1); return reopen(col)

print('--- upgrade from original N4 only (studied, FSRS on)')
for label, kw in (('default settings', {}), ('merge + If newer', dict(merge=True)), ('merge + Always', ALWAYS),
                  ('merge + Always + scheduling + presets', dict(ALWAYS, with_scheduling=True, with_deck_configs=True))):
    col = study(start((SRC, {}))); c0, r0, n0 = cards(col), revlog(col), notes(col)
    assert r0 and any('"s":' in r[15] for r in c0.values())
    col, log = load(col, NEW, **kw)
    same = cards(col) == c0 and revlog(col) == r0 and col.note_count() == 668 and col.card_count() == 1336
    check(f'{label}: all 1336 card rows and the review log unchanged, no duplicate notes', same, log)
    if not kw:
        check(f'{label}: notes not upgraded (expected: skipped as conflicting)', notes(col) == n0 and log['conflicting'] == 668)
        continue
    nt = col.models.get(C['note_type_id'])
    want = (lambda g: S[g][0][:3]) if label == 'merge + If newer' else (lambda g: corrected(g, S[g][0]))
    check(f'{label}: note type upgraded to 8 fields with the N5 design; ' + ('original text (notes skipped by If newer)' if label == 'merge + If newer' else 'corrected text') + ' and tags intact',
          [f['name'] for f in nt['flds']] == FIELDS and nt['tmpls'][0]['qfmt'] == REF['tmpls'][0]['qfmt'] and nt['tmpls'][0]['afmt'] == REF['tmpls'][0]['afmt']
          and nt['css'] == REF['css'] and all(v[0][:3] == want(g) and v[1] == S[g][1] for g, v in notes(col).items()))
    info(label, 'templates afterwards:', [t['name'] for t in nt['tmpls']])
    if label == 'merge + Always':
        col.models.remove_template(nt, nt['tmpls'][1]); col.models.update_dict(nt); col = reopen(col)
        check('after removing "JLPT EN to JP": 668 recognition cards identical, review log kept',
              cards(col) == {k: v for k, v in c0.items() if v[3] == 0} and revlog(col) == r0)

def n5_state(col):
    guids = set(N5GUIDS); n = {g: v for g, v in notes(col).items() if g in guids}
    nids = {v[4] for v in n.values()}
    c = {k: v for k, v in cards(col).items() if v[1] in nids}
    nt = {mid: {k: v for k, v in col.models.get(mid).items() if k not in ('usn', 'did')} for mid in {v[3] for v in n.values()}}
    deck = col.decks.get(col.decks.id_for_name(N5DECK))
    media = {f: sha(os.path.join(col.media.dir(), f)) for f in os.listdir(col.media.dir()) if not f.startswith(C['audio_prefix'])}
    log = [r for r in revlog(col) if r[1] in c]
    return n, c, nt, deck, media, log
base = start((N5, {})); N5GUIDS = base.db.list('select guid from notes')
check('N5 reference: 718 notes, 1436 media, no GUID shared with N4', len(N5GUIDS) == 718 and len(os.listdir(base.media.dir())) == 1436 and not set(N5GUIDS) & set(S))
n4_ok = lambda col: (lambda n: set(S) <= set(n) and all(n[g][0][:3] == corrected(g, S[g][0]) and n[g][1] == S[g][1] for g in S))(notes(col))

print('--- N4 into a studied collection holding accepted N5 v0.6.0')
for label, kw in (('default settings', {}), ('merge + Always', ALWAYS)):
    col = study(start((N5, {}))); a, rl, sc = n5_state(col), revlog(col), scm(col)
    col, log = load(col, NEW, **kw)
    b = n5_state(col)
    check(f'{label}: mixed collection holds 1436 N5 + 668 N4 media files, no name clash', n4_media(col) == AUDIO and len(os.listdir(col.media.dir())) == 2104)
    if kw.get('merge'):     # Anki re-saves the note type when merging: compare its content, report the timestamp
        info(label, 'N5 note type mtime re-stamped by the merge:', [(a[2][k]['mod'], b[2][k]['mod']) for k in a[2]])
        content = lambda t: (t[0], t[1], {k: {x: y for x, y in v.items() if x != 'mod'} for k, v in t[2].items()}, *t[3:])
        check(f'{label}: N5 notes, cards, deck, media, review log identical; note type identical except its mtime', content(b) == content(a) and revlog(col) == rl)
        a = b
    else:
        check(f'{label}: N5 notes, cards, note type, deck, media, review log identical', b == a and revlog(col) == rl)
    check(f'{label}: adds 668 N4 notes/cards to the one shared note type', col.note_count() == col.card_count() == 1386 and log['new'] == 668
          and used(col) == [('Ocean & Ember JLPT', 8, 1, 1386)] and n4_ok(col), used(col))
    check(f'{label}: all N4 cards are in the N4 deck and linked to their notes (ID collisions remapped)',
          col.db.scalar('select count(distinct n.guid) from cards c join notes n on n.id=c.nid join decks d on d.id=c.did where d.name=?', C['deck_name']) == 668)
    check(f'{label}: no schema change (no one-way sync forced by the import)', scm(col) == sc)
    col, log = load(col, NEW, **kw)
    d = n5_state(col)
    nomod = lambda t: (t[0], t[1], {k: {x: y for x, y in v.items() if x != 'mod' or not kw.get('merge')} for k, v in t[2].items()}, *t[3:])
    check(f'{label}: repeated import adds nothing and leaves N5 as before', log['new'] == 0 and col.note_count() == col.card_count() == 1386 and nomod(d) == nomod(a))

col = start((N5, {})); m = col.models.get(C['note_type_id']); m['css'] += '\n/* my edit */'; col.models.update_dict(m); col = reopen(col); a = n5_state(col)
col, _ = load(col, NEW)
check('a local CSS edit to the N5 note type survives a default N4 import', n5_state(col) == a and '/* my edit */' in col.models.get(C['note_type_id'])['css'])

col = study(start((NEW, {}))); c0, r0, n0 = cards(col), revlog(col), notes(col)
col, log = load(col, N5)
check('reverse order (N4 first, then N5 v0.6.0): N4 untouched, one note type', all(cards(col)[k] == v for k, v in c0.items()) and revlog(col) == r0
      and all(notes(col)[g] == v for g, v in n0.items()) and used(col) == [('Ocean & Ember JLPT', 8, 1, 1386)], log)

print('--- collections holding BOTH original N4 and N5')
orders = (('N5 then original N4', ((N5, {}), (SRC, {}))), ('original N4 then N5', ((SRC, {}), (N5, {}))))
def route_convert(col, mid):
    old = [m for m in types(col) if len(m['flds']) == 3 and col.models.use_count(m)][0]
    req = col.models.change_notetype_info(old_notetype_id=old['id'], new_notetype_id=mid).input
    del req.new_fields[:]; req.new_fields.extend([0, 1, 2, -1, -1, -1, -1, -1]); del req.new_templates[:]; req.new_templates.extend([0])
    del req.note_ids[:]; req.note_ids.extend(col.db.list('select id from notes where mid=?', old['id']))
    col.models.change_notetype_of_notes(req); return reopen(col)
for label, steps in orders:
    col = study(start(*steps)); a, c0, r0, n0 = n5_state(col), cards(col), revlog(col), notes(col)
    col, log = load(col, NEW)
    check(f'{label}, default import: nothing changes', n5_state(col) == a and cards(col) == c0 and revlog(col) == r0 and notes(col) == n0, log)
    h = study(start(*steps)); n5before = h.card_count(); h, _ = load(h, NEW, merge=True)
    info(f'{label}, HAZARD with Merge note types ticked: cards {n5before} -> {h.card_count()} (English-to-Japanese cards created for N5)')
    # supported route: Change Note Type
    old = [m for m in types(col) if len(m['flds']) == 3 and col.models.use_count(m)][0]
    n5mid = next(iter(a[2]))
    req = col.models.change_notetype_info(old_notetype_id=old['id'], new_notetype_id=n5mid).input
    del req.new_fields[:]; req.new_fields.extend([0, 1, 2, -1, -1, -1, -1, -1]); del req.new_templates[:]; req.new_templates.extend([0])
    del req.note_ids[:]; req.note_ids.extend(col.db.list('select id from notes where mid=?', old['id']))
    keep = {k: v[:16] for k, v in c0.items() if v[3] == 0}
    col.models.change_notetype_of_notes(req); col = reopen(col)
    b = n5_state(col)
    check(f'{label}, Change Note Type: N5 identical; all 1386 recognition card states and review log unchanged; N4 reverse cards removed',
          b == a and {k: v[:16] for k, v in cards(col).items()} == keep and revlog(col) == r0 and col.card_count() == 1386
          and used(col) == [(col.models.get(n5mid)['name'], 8, 1, 1386)] and all(notes(col)[g][0][:3] == S[g][0][:3] for g in S), used(col))
    state = (cards(col), revlog(col), notes(col))
    col, log = load(col, NEW)
    check(f'{label}, default import after Change Note Type: nothing changes', (cards(col), revlog(col), notes(col)) == state and n5_state(col) == a, log)
    early = study(start(*steps)); early = route_convert(early, next(iter(n5_state(early)[2]))); early.db.execute('update notes set mod=? where guid in (%s)' % ','.join('?' * len(S)), C['build_mod'] - 100, *S); early = reopen(early); ec, er = cards(early), revlog(early)
    early, elog = load(early, NEW)
    check(f'{label}, converted before this build (note time set back): default import delivers all fields and audio; cards and review log unchanged', all(notes(early)[g][0] == [data[g][k] for k in FIELDS] for g in S) and cards(early) == ec and revlog(early) == er and n4_media(early) == AUDIO, elog)
    kept = cards(col); col, log = load(col, NEW, notes=1)
    check(f'{label}, then Update notes: Always with Merge unticked: all eight fields arrive; cards and review log unchanged; no new cards',
          all(notes(col)[g][0] == [data[g][k] for k in FIELDS] for g in S) and cards(col) == kept and revlog(col) == r0 and col.card_count() == 1386, log)
    info(f'{label}: shared note type ID afterwards =', n5mid, '(package ID)' if n5mid == C['note_type_id'] else '(differs from package ID)')

print('--- N5 that was itself upgraded from the original download (two templates)')
ORIG5 = 'ref_n5/open-anki-jlpt-n5-deck-v0.3.0.apkg'
col = study(start((ORIG5, {}), (N5, ALWAYS))); a, c0 = n5_state(col), cards(col)
col, log = load(col, NEW)
check('default import: N5 identical, N4 added in its own copy of the note type, 668 new cards', n5_state(col) == a and col.card_count() == len(c0) + 668, used(col))

col = study(start((SRC, {}), (N5, ALWAYS))); c0, r0, n0 = cards(col), revlog(col), notes(col)
col, log = load(col, NEW)
check('original N4 then N5 merged into one two-template type: default N4 import changes no card, note or review', cards(col) == c0 and revlog(col) == r0 and notes(col) == n0, log)

print('--- later-release update path (simulated content update, not a real release)')
later = start((NEW, {})); nid = later.db.scalar('select id from notes order by id'); n = later.get_note(nid)
n['example_ja'], n['example_en'] = '<u>test</u>', '<u>test</u>'; later.update_note(n); target = n.guid
later.db.execute('update notes set mod=? where id=?', C['build_mod'] + 86400 * 400, nid)
later.db.execute('update cards set mod=? where nid=?', C['build_mod'], nid)
v2 = os.path.join(tempfile.mkdtemp(), 'later.apkg')
later.export_anki_package(out_path=v2, limit=DeckIdLimit(later.decks.id_for_name(C['deck_name'])),
                          options=ExportAnkiPackageOptions(with_scheduling=False, with_media=True, legacy=True))
for label, steps in (('N4 only', ((NEW, {}),)), ('N5 + N4', ((N5, {}), (NEW, {})))):
    col = study(start(*steps)); c0, r0 = cards(col), revlog(col); a = n5_state(col) if len(steps) == 2 else None
    col, log = load(col, v2)
    check(f'{label}: content arrives with default settings, scheduling and review log unchanged, N5 identical',
          notes(col)[target][0][4] == '<u>test</u>' and log['updated'] == 1 and cards(col) == c0 and revlog(col) == r0
          and (a is None or n5_state(col) == a), log)
print('--- later releases where the note type ID is not the package ID (limitation probe)')
def route(steps):
    col = start(*steps)
    old = [m for m in types(col) if len(m['flds']) == 3 and col.models.use_count(m)][0]
    mid = next(iter(n5_state(col)[2]))
    req = col.models.change_notetype_info(old_notetype_id=old['id'], new_notetype_id=mid).input
    del req.new_fields[:]; req.new_fields.extend([0, 1, 2, -1, -1, -1, -1, -1]); del req.new_templates[:]; req.new_templates.extend([0])
    del req.note_ids[:]; req.note_ids.extend(col.db.list('select id from notes where mid=?', old['id']))
    col.models.change_notetype_of_notes(req); return reopen(col)
for label, make in (('original N4 then N5, after Change Note Type', lambda: route(((SRC, {}), (N5, {})))),
                    ('N5 upgraded from original, then N4', lambda: start((ORIG5, {}), (N5, ALWAYS), (NEW, {})))):
    for setting, kw in (('default', {}), ('merge + Always', ALWAYS)):
        col = study(make()); c0, r0, a = cards(col), revlog(col), n5_state(col)
        col, log = load(col, v2, **kw)
        content = lambda t: (t[0], t[1], {k: {x: y for x, y in v.items() if x != 'mod'} for k, v in t[2].items()}, *t[3:])
        info(f'{label}, later release with {setting}: update arrived={notes(col)[target][0][4] == "<u>test</u>"}', log,
             f'cards {len(c0)}->{col.card_count()}', f'old card rows kept={all(cards(col).get(k) == v for k, v in c0.items())}',
             f'revlog kept={revlog(col) == r0}', f'N5 content kept={content(n5_state(col)) == content(a)}')
check('accepted N5 package still byte-identical', sha(N5) == C['n5_reference_sha256'])

print('--- content shape')
import unicodedata
K = re.compile(r'[\u3400-\u9fff\uf900-\ufaff々]')
def shape(r):
    has = bool(K.search(r['expression'])); v = unicodedata.normalize('NFC', r['sino_vietnamese'])
    if not has: return not v and r['hv_status'] == 'kana_only'
    if not v: return r['hv_status'] == 'review_blank' and bool(r['hv_note'])
    forms = [f for f in re.split(r'\s*[;；、]\s*', r['expression']) if K.search(f)]
    groups = v.split('; ')
    return len(groups) == len(forms) and all(len(g.split()) == len(K.findall(f)) and all(c == ' ' or (c.isalpha() and c.isupper()) for c in g) for g, f in zip(groups, forms))
bad = [r['expression'] for r in data.values() if not shape(r)]
check('kana-only blank; each Kanji form has one uppercase syllable per Kanji; every blank Kanji note has a documented reason', not bad, bad[:5])

print('--- upgrade from v0.4.0 and v0.3.0')
V4, V3 = os.path.abspath(C['previous_release_apkg']), os.path.abspath('ocean-and-ember-jlpt-n4-v0.3.0.apkg')
p = start((V4, {})); P0 = notes(p); newcol = start((NEW, {}))
check('only expression_audio differs from v0.4.0; GUIDs, tags, note IDs, card IDs identical; all 668 notes newer',
      set(P0) == set(B) and all(P0[g][1] == B[g][1] and P0[g][4] == B[g][4] and B[g][2] > P0[g][2] and [k for k, a, b in zip(FIELDS, P0[g][0], B[g][0]) if a != b] == ['expression_audio'] for g in P0)
      and set(map(tuple, p.db.all('select id,nid,ord from cards'))) == set(map(tuple, newcol.db.all('select id,nid,ord from cards'))))
for ver, prev in (('v0.4.0', V4), ('v0.3.0', V3)):
    for label, steps in ((ver + ' only', ((prev, {}),)), ('N5 v0.6.0 + ' + ver, ((N5, {}), (prev, {})))):
        col = study(start(*steps)); c0, r0 = cards(col), revlog(col); a = n5_state(col) if len(steps) == 2 else None
        col, log = load(col, NEW); n = notes(col)
        check(f'studied {label} -> v0.5.0, default settings: 668 updated, content and audio correct, cards and review log unchanged' + ('; N5 identical' if a else ''),
              log['updated'] == 668 and log['new'] == 0 and all(n[g][0] == B[g][0] for g in B) and n4_media(col) == AUDIO and cards(col) == c0 and len(r0) > 0 and revlog(col) == r0
              and (a is None or n5_state(col) == a), log)
        state = (cards(col), revlog(col), notes(col))
        col, log = load(col, NEW)
        check(f'{label}: second import of v0.5.0 changes nothing', (cards(col), revlog(col), notes(col)) == state and log['new'] == log['updated'] == 0, log)
for when, offset in (('before this build', -100), ('after this build', 100)):
    col = study(start((V4, {}))); g = next(iter(data))
    n = col.get_note(col.db.scalar('select id from notes where guid=?', g)); n.add_tag('mine'); col.update_note(n)
    col.db.execute('update notes set mod=? where guid=?', C['build_mod'] + offset, g); col = reopen(col); col, log = load(col, NEW)
    kept = 'mine' in notes(col)[g][1]
    check(f'a note edited locally {when}: ' + ('the edit is OVERWRITTEN and audio arrives' if offset < 0 else 'the edit is kept and that note gets no audio'),
          (not kept and notes(col)[g][0] == B[g][0]) if offset < 0 else (kept and not notes(col)[g][0][6]), log)
upgraded = load(start((V4, {})), NEW)[0]
info('deck description carries the credit after upgrading from v0.4.0:', 'VOICEVOX' in upgraded.decks.by_name(C['deck_name'])['desc'],
     '| on a clean import:', 'VOICEVOX' in newcol.decks.by_name(C['deck_name'])['desc'])
print(f'{sum(results)}/{len(results)} passed')
sys.exit(0 if all(results) else 1)
