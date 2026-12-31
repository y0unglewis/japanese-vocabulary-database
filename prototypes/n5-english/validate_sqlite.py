"""Static package checks without the anki library. Does NOT import into Anki or render cards.
Usage: python validate_sqlite.py NEW.apkg base/previous.apkg base/v0.1.apkg vocabulary.tsv"""
import csv, hashlib, json, os, re, sqlite3, sys, tempfile, unicodedata, zipfile
import lock
from checks import marked, on_target
NEW, PREV, V01, TSV = sys.argv[1:5]
rows = {r["guid"]: r for r in csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t")}
results = []
def check(name, ok):
    results.append(ok); print("PASS" if ok else "FAIL", name)
def load(p):
    d = tempfile.mkdtemp(); z = zipfile.ZipFile(p); assert z.testzip() is None
    z.extract("collection.anki21", d); c = sqlite3.connect(os.path.join(d, "collection.anki21"))
    o = dict(z={n: z.read(n) for n in z.namelist() if n != "collection.anki21"},
             ok=c.execute("pragma integrity_check").fetchall() == [("ok",)],
             notes={g: (f.split("\x1f"), t, m, mod, i, s, cs) for i, g, f, t, m, mod, s, cs in
                    c.execute("select id,guid,flds,tags,mid,mod,sfld,csum from notes")},
             cards=c.execute("select * from cards order by id").fetchall(),
             revlog=c.execute("select * from revlog order by id").fetchall(),
             col=c.execute("select models,decks,dconf,conf from col").fetchone())
    c.close(); return o
new, prev, v01 = load(NEW), load(PREV), load(V01)
N, P_, V = new["notes"], prev["notes"], v01["notes"]
def nt(o):
    m = json.loads(o["col"][0])["2000494194"]
    return (m["name"], [f["name"] for f in m["flds"]], [(t["name"], t["qfmt"], t["afmt"]) for t in m["tmpls"]], m["css"])
def link(o): guid = {v[4]: g for g, v in o["notes"].items()}; return [(c[0], guid[c[1]], c[3]) for c in o["cards"]]
check("ZIP and SQLite integrity OK", new["ok"])
check("718 notes and 718 cards", len(N) == 718 and len(new["cards"]) == 718)
check("GUIDs identical to v0.1, previous release and TSV", set(N) == set(V) == set(P_) == set(rows))
check("card IDs, GUID links and ordinals identical to v0.1", link(new) == link(v01))
check("cards, review log, note types, decks and config tables identical to previous release",
      new["cards"] == prev["cards"] and new["revlog"] == prev["revlog"] and new["col"][0] == prev["col"][0] and new["col"][2:] == prev["col"][2:]
      and {(d["name"], d["desc"].split("<p style=\"text-align:center\">Vocabulary")[0]) for d in json.loads(new["col"][1]).values()}
          == {(d["name"], d["desc"].split("<p style=\"text-align:center\">Vocabulary")[0]) for d in json.loads(prev["col"][1]).values()})
check("note type name, fields, templates and CSS identical to v0.1", nt(new) == nt(v01) and all(v[2] == 2000494194 for v in N.values()))
man = {m["filename"]: m["sha256"] for m in csv.DictReader(open("audio_manifest.tsv", encoding="utf-8"), delimiter="\t")}
sman = {m["filename"]: m["sha256"] for m in csv.DictReader(open("sentence_manifest.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)}
med = json.loads(new["z"]["media"]); pmed = json.loads(prev["z"]["media"])
check("718 vocabulary MP3s byte-identical to previous release",
      len(pmed) == 718 and {n: new["z"][i] for i, n in med.items() if n in man} == {n: prev["z"][i] for i, n in pmed.items()})
check("meta and stub database identical to previous release", all(new["z"][k] == prev["z"][k] for k in ("meta", "collection.anki2") if k in prev["z"]))
check("media map is exactly the manifest files with matching checksums",
      sorted(med.values()) == sorted([*man, *sman]) and len(man) == len(sman) == 718 and len(med) == 1436\
      and all(hashlib.sha256(new["z"][i]).hexdigest() == {**man, **sman}[n] for i, n in med.items()))
L = {(c["guid"], c["field"]): c["new"] for c in csv.DictReader(open("corrections.tsv", encoding="utf-8"), delimiter="\t")}
FIELDS = "expression reading meaning sino_vietnamese example_ja example_en".split()
check("tags unchanged; first three fields equal TSV; sort field follows expression",
      all(N[g][0][:3] == [rows[g][k] for k in FIELDS[:3]] and N[g][1] == V[g][1] and str(N[g][5]) == N[g][0][0] for g in N))
F = nt(new)[1]
check("enrichment fields equal TSV", all(N[g][0][3:] == [rows[g][k] for k in F[3:]] for g in N))
check("vocabulary audio unchanged on 718 notes; 718 manual-play sentence references, no autoplay",
      all(v[0][6] == P_[g][0][6] and v[0][6].startswith("[sound:oe5_") and re.fullmatch(r'<audio controls [^<>]*src="oe6s_[0-9a-f]+\.mp3"></audio>', v[0][7])
          and "autoplay" not in v[0][7] for g, v in N.items()))
check("filled fields changed only as logged", all(not x or x == y or L.get((g, FIELDS[i])) == y for g in N for i, (x, y) in enumerate(zip(P_[g][0], N[g][0]))))
check("changed notes have a newer modification time, others are untouched",
      all((N[g][3] > P_[g][3]) if N[g][0] != P_[g][0] else (N[g][3] == P_[g][3]) for g in N))
ex = json.load(open("PROGRESS.json", encoding="utf-8"))["examples"]
done, pend = set(ex["processed_guids"]), set(ex["pending_guids"])
ja = {g for g, v in N.items() if v[0][4]}; en = {g for g, v in N.items() if v[0][5]}
check(f"example coverage equals processed GUIDs ({len(done)} done, {len(pend)} pending)", ja == done and not done & pend and done | pend == set(rows))
check("Japanese and English always present together", ja == en)
check("one well-formed underline in each sentence", all(marked(rows[g][k]) for g in done for k in ("example_ja", "example_en")))
check("underlined Japanese starts like the expression or reading", all(on_target(rows[g]) for g in done))
check("no duplicate Japanese sentences", len({rows[g]["example_ja"] for g in done}) == len(done))
def locked():
    try: lock.verify(rows); return set(lock.load()) == done
    except AssertionError: return False
check("sentences match examples_lock.json", locked())
K = re.compile(r"[\u3400-\u9fff\uf900-\ufaff々]")
def shape(r):
    s = r["sino_vietnamese"]
    if not s: return r["hv_status"] in ("kana_only", "review_blank") and bool(K.search(r["expression"])) == (r["hv_status"] == "review_blank")
    return len(s.replace(";", "").split()) == len(K.findall(r["expression"])) and all(c in " ;" or (c.isalpha() and c.isupper()) for c in unicodedata.normalize("NFC", s))
check("one uppercase reading per Kanji; kana-only words blank", all(shape(r) for r in rows.values()))
print(f"{sum(results)}/{len(results)} passed")
print("INFO NOT RUN (needs the anki library): import/upgrade tests, card rendering, Check Database")
sys.exit(not all(results))
