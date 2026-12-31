"""Stdlib fallback for build_n5.py, for machines without the anki library.
Usage: python build_n5_sqlite.py base/<previous release>.apkg vocabulary.tsv OUT.apkg
Edits notes.flds in the legacy collection.anki21 only; note type, cards, decks and the other ZIP members are copied as is."""
import csv, hashlib, html, json, os, re, sqlite3, sys, tempfile, time, zipfile
import lock
SRC, TSV, OUT = sys.argv[1:4]
FIELDS = "expression reading meaning sino_vietnamese example_ja example_en expression_audio example_audio".split()
rows = {r["guid"]: r for r in csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t")}
lock.verify(rows)
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(SRC) as zin:
    db = os.path.join(d, "collection.anki21")
    open(db, "wb").write(zin.read("collection.anki21"))
    c = sqlite3.connect(db)
    notes = c.execute("select id,guid,flds,mod from notes").fetchall()
    assert {n[1] for n in notes} == set(rows), "TSV and package GUIDs differ"
    now = max(int(time.time()), max(n[3] for n in notes) + 1)
    changed = 0
    for nid, g, flds, _ in notes:
        f = flds.split("\x1f"); r = rows[g]
        assert len(f) == len(FIELDS)
        new = [r[k] or f[i] for i, k in enumerate(FIELDS)]
        if new != f:
            first = html.unescape(re.sub(r"<[^>]+>", "", new[0])).strip()
            c.execute("update notes set flds=?, sfld=?, csum=?, mod=?, usn=-1 where id=?",
                      ("\x1f".join(new), first, int(hashlib.sha1(first.encode()).hexdigest()[:8], 16), now, nid)); changed += 1
    files = {r["expression_audio"][7:-1]: "audio" for r in rows.values()}
    files.update({re.search(r'src="([^"]+)"', r["example_audio"]).group(1): "audio_sentences" for r in rows.values()})
    old = '<p style="text-align:center">Vocabulary audio: VOICEVOX:四国めたん</p>'
    credit = '<p style="text-align:center">Vocabulary and sentence audio: VOICEVOX:四国めたん</p>'
    decks = json.loads(c.execute("select decks from col").fetchone()[0])
    for deck in decks.values():
        if deck["name"] == "Open Anki JLPT N5 Deck" and credit not in deck["desc"]:
            deck.update(desc=deck["desc"].replace(old, "") + credit, mod=now, usn=-1); c.execute("update col set decks=?", (json.dumps(decks),))
    c.commit(); c.close()
    media = json.loads(zin.read("media"))          # keep the base package's files, append the new ones
    add = [n for n in files if n not in set(media.values())]
    first = max(map(int, media), default=-1) + 1
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for i in zin.infolist():
            if i.filename != "media":
                zout.writestr(i.filename, open(db, "rb").read() if i.filename == "collection.anki21" else zin.read(i.filename))
        zout.writestr("media", json.dumps({**media, **{str(first + k): n for k, n in enumerate(add)}}))
        for k, n in enumerate(add):
            zout.write(os.path.join(files[n], n), str(first + k))
print("built", OUT, "notes changed:", changed)
