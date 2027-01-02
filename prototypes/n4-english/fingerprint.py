"""Content fingerprint of a release APKG (ignores ZIP and SQLite byte layout). Usage: python fingerprint.py A.apkg [B.apkg]"""
import hashlib, json, os, sqlite3, sys, tempfile, zipfile
def fp(p):
    z = zipfile.ZipFile(p); d = tempfile.mkdtemp(); z.extract('collection.anki21', d); db = sqlite3.connect(os.path.join(d, 'collection.anki21'))
    models, decks = db.execute('select models,decks from col').fetchone()
    content = [db.execute('select id,guid,mid,mod,tags,flds from notes order by id').fetchall(),
               db.execute('select id,nid,did,ord,mod,type,queue,due,ivl,reps,data from cards order by id').fetchall(),
               [{k: v for k, v in m.items() if k not in ('usn', 'did')} for i, m in sorted(json.loads(models).items()) if m['name'].startswith('Ocean')],
               [(x['id'], x['name'], x.get('desc', '')) for i, x in sorted(json.loads(decks).items()) if x['name'] != 'Default'],
               sorted((n, hashlib.sha256(z.read(i)).hexdigest()) for i, n in json.loads(z.read('media')).items())]
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
prints = [fp(p) for p in sys.argv[1:]]
for p, h in zip(sys.argv[1:], prints): print(h, os.path.basename(p))
sys.exit(0 if len(set(prints)) == 1 else 1)
