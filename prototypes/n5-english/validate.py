"""Usage: python validate.py NEW.apkg base/previous.apkg base/v0.1.apkg base/original.apkg vocabulary.tsv
Run from the checkpoint folder (reads PROGRESS.json and examples_lock.json)."""
import csv, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unicodedata
import lock
from checks import marked, on_target
from anki.collection import Collection, ImportAnkiPackageRequest as Req, ImportAnkiPackageOptions as Opt
NEW, PREV, V01, ORIG, TSV = map(os.path.abspath, sys.argv[1:6])
MID = 2000494194
rows = {r["guid"]: r for r in csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t")}
results = []
def check(name, ok):
    results.append(ok); print("PASS" if ok else "FAIL", name)
L = {}                                   # (guid, field) -> (value before the review, final value)
for c in csv.DictReader(open("corrections.tsv", encoding="utf-8"), delimiter="\t"):
    k = (c["guid"], c["field"]); L[k] = (L.get(k, (c["old"],))[0], c["new"])
FIELDS = "expression reading meaning sino_vietnamese example_ja example_en expression_audio example_audio".split()
def fresh(): return Collection(os.path.join(tempfile.mkdtemp(), "c.anki2"))
def imp(col, p, **kw): col.import_anki_package(Req(package_path=p, options=Opt(**kw)))
def notes(col): return {g: (f.split("\x1f"), t, m) for g, f, t, m in col.db.execute("select guid,flds,tags,mid from notes")}
def cards(col): return col.db.all("select c.id,n.guid,c.ord from cards c join notes n on n.id=c.nid order by c.id")
def state(col): return (col.db.all("select id,nid,did,ord,type,queue,due,ivl,factor,reps,lapses,left,flags,data from cards order by id"),
                        col.db.all("select * from revlog order by id"))
def nt(col):
    m = col.models.get(MID)
    return (m["name"], [f["name"] for f in m["flds"]], [(t["name"], t["qfmt"], t["afmt"]) for t in m["tmpls"]], m["css"])
a, b = fresh(), fresh(); imp(a, V01); imp(b, NEW)
A, B = notes(a), notes(b)
check("718 notes and 718 cards", len(B) == 718 and len(cards(b)) == 718)
check("GUIDs identical to v0.1 and TSV", set(A) == set(B) == set(rows))
check("card IDs, GUID links and ordinals identical to v0.1", cards(a) == cards(b))
check("note type ID, fields, template and CSS identical to v0.1", nt(a) == nt(b) and all(v[2] == MID for v in B.values()))
check("tags unchanged; expression/reading/meaning equal TSV and differ from v0.1 only as logged in corrections.tsv",
      all(A[g][1] == B[g][1] and B[g][0][:3] == [rows[g][k] for k in FIELDS[:3]]
          and all(A[g][0][i] == B[g][0][i] or L.get((g, FIELDS[i])) == (A[g][0][i], B[g][0][i]) for i in range(3)) for g in A))
check("enrichment fields equal TSV", all(B[g][0][3:] == [rows[g][k] for k in nt(b)[1][3:]] for g in B))
import gen_audio as G, numpy as np, zipfile
MAN = G.load_manifest(); FILE = {g: MAN[g]["filename"] for g in rows}; SHA = {m["filename"]: m["sha256"] for m in MAN.values()}
sha = lambda data: hashlib.sha256(data).hexdigest()
import gen_sentences as GS
SMAN = GS.load_manifest(); SFILE = {g: SMAN[g]["filename"] for g in rows}; SSHA = {m["filename"]: m["sha256"] for m in SMAN.values()}
check("718/718 expression_audio references match the manifest",
      len(MAN) == 718 and all(B[g][0][6] == f"[sound:{FILE[g]}]" and MAN[g]["status"] == "ok" for g in rows))
check("718/718 example_audio manual-play references match the sentence manifest",
      len(SMAN) == 718 and all(B[g][0][7] == GS.tag(SFILE[g]) and SMAN[g]["status"] == "ok" for g in rows))
check("718 distinct filenames, each derived from its note's content and settings",
      len(set(FILE.values())) == 718 and all(FILE[g] == G.filename(rows[g]) for g in rows))
z = zipfile.ZipFile(NEW); media = {name: z.read(i) for i, name in json.loads(z.read("media")).items()}
OVR = GS.overrides()
check("718 distinct sentence filenames derived from content and settings; no collision with vocabulary",
      len(set(SFILE.values())) == 718 and not set(SFILE.values()) & set(FILE.values())
      and all(SFILE[g] == GS.filename(rows[g], GS.synthesis_text(rows[g], OVR)) for g in rows))
check("package media is exactly the 1,436 manifest files, byte-identical",
      len(media) == 1436 and set(media) == set(FILE.values()) | set(SFILE.values()) and all(sha(d) == {**SHA, **SSHA}[n] for n, d in media.items()))
zp = zipfile.ZipFile(PREV); prevmedia = {name: zp.read(i) for i, name in json.loads(zp.read("media")).items()}
check("718 vocabulary MP3s byte-identical to previous release", len(prevmedia) == 718 and all(media[n] == d for n, d in prevmedia.items()))
def signal(d):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-f", "mp3", "-i", "-", "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], input=d, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype="<i2") / 32768; loud = x[np.abs(x) > 10 ** (-45 / 20)]
    return len(x) / 24000, 20 * np.log10(np.sqrt(np.mean(loud ** 2))), np.abs(x).max()
S = {n: signal(media[n]) for n in FILE.values()}
dur, rms, peak = (np.array([s[i] for s in S.values()]) for i in range(3))
print(f"INFO audio: duration {dur.min():.2f}-{dur.max():.2f} s, total {dur.sum()/60:.1f} min, speech RMS {rms.min():.1f} to {rms.max():.1f} dBFS, max peak {peak.max():.3f}, {sum(len(media[n]) for n in FILE.values())/1e6:.1f} MB")
check("all MP3s decode; 0.2-6 s, speech RMS -24 to -18 dBFS, no clipping", dur.min() > 0.2 and dur.max() < 6 and rms.min() > -24 and rms.max() < -18 and peak.max() < 0.999)
T = {n: signal(media[n]) for n in SFILE.values()}
sdur, srms, speak = (np.array([s[i] for s in T.values()]) for i in range(3))
print(f"INFO sentence audio: duration {sdur.min():.2f}-{sdur.max():.2f} s, total {sdur.sum()/60:.1f} min, speech RMS {srms.min():.1f} to {srms.max():.1f} dBFS, max peak {speak.max():.3f}, {sum(len(media[n]) for n in SFILE.values())/1e6:.1f} MB")
check("all sentence MP3s decode; 0.8-12 s, speech RMS -24 to -18 dBFS, no clipping", sdur.min() > 0.8 and sdur.max() < 12 and srms.min() > -24 and srms.max() < -18 and speak.max() < 0.999)
def spoken_seconds(d):     # first to last voiced 10 ms frame, minus pauses of 150 ms or more (commas, full stops)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "mp3", "-i", "-", "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], input=d, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype="<i2") / 32768
    on = np.flatnonzero([np.sqrt(np.mean(x[i:i + 240] ** 2)) > 10 ** (-45 / 20) for i in range(0, len(x) - 239, 240)])
    gaps = np.diff(on) - 1
    return (on[-1] - on[0] + 1 - gaps[gaps >= 15].sum()) / 100
rate = np.array([spoken_seconds(media[SFILE[g]]) / len(SMAN[g]["phonemes"].replace(" ", "").replace("、", "")) for g in rows])
print(f"INFO sentence audio: {rate.min():.3f}-{rate.max():.3f} s per kana, pauses excluded")
check("sentence speaking time proportionate to its reading (0.08-0.35 s per kana, pauses excluded)", rate.min() > 0.08 and rate.max() < 0.35)
REV = {x["guid"]: x for x in GS.read(GS.READ)}
check("sentence synthesis input and engine morae equal the reviewed readings (not a listening test)",
      all(SMAN[g]["phonemes"] == REV[g]["reading"] and SMAN[g]["synthesis_text"] == REV[g]["synthesis_text"] == GS.synthesis_text(rows[g], OVR)
          and SMAN[g]["sentence"] == GS.plain(rows[g]["example_ja"]) for g in rows))
def spoken(g):
    want = [G.norm(G.SPOKEN.get(x, x)) for x in G.variants(rows[g]["reading"])]
    return want == [G.norm(x) for x in MAN[g]["phonemes"].split(" / ")]
check("engine morae recorded in the manifest equal every verified reading (not a listening test)", all(map(spoken, rows)))
pv = fresh(); imp(pv, PREV); PV = notes(pv)
check("only example_audio differs from the previous release (other fields and tags identical)",
      set(PV) == set(B) and all(PV[g][0][:7] == B[g][0][:7] and PV[g][1] == B[g][1] and PV[g][0][7] == "" for g in PV))
def has_media(col):
    d = col.media.dir(); return all(os.path.exists(os.path.join(d, f)) and sha(open(os.path.join(d, f), "rb").read()) == SHA[f] for f in FILE.values()) and all(os.path.exists(os.path.join(d, f)) and sha(open(os.path.join(d, f), "rb").read()) == SSHA[f] for f in SFILE.values())
m = fresh(); imp(m, NEW); mc = m.media.check()
check("clean import: all media present, none missing or unused", has_media(m) and not mc.missing and not mc.unused)
from anki.collection import ExportAnkiPackageOptions, DeckIdLimit
rt = os.path.join(tempfile.mkdtemp(), "rt.apkg")
m.export_anki_package(out_path=rt, limit=DeckIdLimit(m.decks.id_for_name("Open Anki JLPT N5 Deck")),
    options=ExportAnkiPackageOptions(with_scheduling=True, with_deck_configs=False, with_media=True, legacy=True))
check("re-export from Anki keeps all 1,436 files", set(json.loads(zipfile.ZipFile(rt).read("media")).values()) == set(FILE.values()) | set(SFILE.values()))
check("cards and note type as previous release; filled fields changed only as logged", set(PV) == set(B) and cards(pv) == cards(b) and nt(pv) == nt(b)
      and all(PV[g][1] == B[g][1] and all(not x or x == y or L.get((g, FIELDS[i])) == (x, y) for i, (x, y) in enumerate(zip(PV[g][0], B[g][0]))) for g in PV))
check("every logged correction is in the package", all(B[g][0][FIELDS.index(k)] == new for (g, k), (old, new) in L.items() if k in FIELDS))
ex = json.load(open("PROGRESS.json", encoding="utf-8"))["examples"]
done, pend = set(ex["processed_guids"]), set(ex["pending_guids"])
have_ja = {g for g, v in B.items() if v[0][4]}; have_en = {g for g, v in B.items() if v[0][5]}
check(f"example coverage equals processed GUIDs ({len(done)} done, {len(pend)} pending)",
      have_ja == done and not done & pend and done | pend == set(rows))
check("Japanese and English always present together", have_ja == have_en)
check("one well-formed underline in each sentence", all(marked(rows[g][k]) for g in done for k in ("example_ja", "example_en")))
check("underlined Japanese starts like the expression or reading", all(on_target(rows[g]) for g in done))
def locked():
    try: lock.verify(rows); return set(lock.load()) == done
    except AssertionError: return False
check("sentences match examples_lock.json", locked())
tmp = tempfile.mkdtemp()
for f in ("vocabulary.tsv", "PROGRESS.json", "examples_lock.json", "apply_examples.py", "checks.py", "lock.py", "build_n5.py"): shutil.copy(f, tmp)
shutil.copy("examples/batch01.txt", tmp)
def run(*a): return subprocess.run([sys.executable, *a], cwd=tmp, capture_output=True, text=True)
P = json.load(open(f"{tmp}/PROGRESS.json", encoding="utf-8"))   # rewind progress so batch 1 targets filled rows again
T = P["examples"]; T["pending_guids"] = T["processed_guids"] + T["pending_guids"]; T["processed_guids"] = []
json.dump(P, open(f"{tmp}/PROGRESS.json", "w", encoding="utf-8"))
r1 = run("apply_examples.py", "batch01.txt")
s = open(f"{tmp}/vocabulary.tsv", encoding="utf-8").read()
open(f"{tmp}/vocabulary.tsv", "w", encoding="utf-8").write(s.replace("<u>Oh</u>", "<u>Ah</u>"))
r2 = run("build_n5.py", PREV, "vocabulary.tsv", "x.apkg")
check("overwrite guards: re-applying a batch and building from an altered sentence both fail",
      r1.returncode != 0 and "refusing to overwrite" in r1.stderr and r2.returncode != 0 and "changed or lost" in r2.stderr and not os.path.exists(f"{tmp}/x.apkg"))
K = re.compile(r"[\u3400-\u9fff\uf900-\ufaff々]")
def shape(r):
    s = r["sino_vietnamese"]
    if not s: return r["hv_status"] in ("kana_only", "review_blank") and bool(K.search(r["expression"])) == (r["hv_status"] == "review_blank")
    return len(s.replace(";", "").split()) == len(K.findall(r["expression"])) and all(c in " ;" or (c.isalpha() and c.isupper()) for c in unicodedata.normalize("NFC", s))
check("one uppercase reading per Kanji; kana-only words blank", all(shape(r) for r in rows.values()))
refs = {x.split(":")[-1].lstrip("#^/") for _, q, ans in nt(b)[2] for x in re.findall(r"{{(.*?)}}", q + ans)}
check("template references name existing fields", refs <= set(nt(b)[1]))
ok = True
for cid, g, _ in cards(b):
    o = b.get_card(cid).render_output()
    s = rows[g]["sino_vietnamese"]
    ok &= ('class="sino"' in o.answer_text) == bool(s) and s in o.answer_text and 'class="sino"' not in o.question_text
    ja, en = rows[g]["example_ja"], rows[g]["example_en"]
    ok &= ('class="example"' in o.answer_text) == bool(ja) and ja in o.answer_text and en in o.answer_text and 'class="example"' not in o.question_text
check("718 cards render; reading and sentences on back only, only when filled", ok)
def manual(cid, g):
    o = b.get_card(cid).render_output(); found = re.findall(r"<audio[^>]*>", o.answer_text)
    return "<audio" not in o.question_text and found == [GS.tag(SFILE[g]).split("</audio>")[0]] and "autoplay" not in o.answer_text and SFILE[g] not in str(o.answer_av_tags)
check("each card back has exactly one manual sentence player (controls, no autoplay, not in Anki's play queue); front none", all(manual(c, g) for c, g, _ in cards(b)))
def av(cid, g):
    o = b.get_card(cid).render_output()
    return not o.question_av_tags and [getattr(t, "filename", t) for t in o.answer_av_tags] == [FILE[g]]
check("each card back plays exactly its one file (no TTS fallback, no second clip); front is silent", all(av(c, g) for c, g, _ in cards(b)))
check("Check Database OK", b.fix_integrity()[1])
check("no empty cards", not b.get_empty_cards().notes)
imp(b, NEW)
check("re-import adds nothing", len(notes(b)) == 718 and len(cards(b)) == 718)

def study(col):
    ids = [c[0] for c in cards(col)]
    col.decks.select(col.decks.id_for_name("Open Anki JLPT N5 Deck"))
    for _ in range(5):
        c = col.sched.getCard(); col.sched.answerCard(c, 3)
    col.sched.suspend_cards(ids[100:103]); col.set_user_flag_for_cards(2, ids[200:203])
KN = next(g for g, r in rows.items() if r["sino_vietnamese"] and g in done and PV[g][0][:8] != B[g][0][:8])   # changes in this release
def tagged(col):
    n = col.get_note(col.db.scalar("select id from notes where guid=?", KN)); n.add_tag("mytag"); col.update_note(n)
def arrived(col, skip=()): return all(v[0][:8] == [rows[g][k] for k in FIELDS] for g, v in notes(col).items() if g not in skip)
def has_tag(col): return "mytag" in notes(col)[KN][1]
u = fresh(); imp(u, V01); study(u); before = state(u)
imp(u, NEW)
check("upgrade from studied v0.1 (defaults): cards and review log identical", state(u) == before and len(before[1]) == 5)
check("upgrade from v0.1 (defaults): all enrichment and media arrive", arrived(u) and has_media(u))

e = fresh(); imp(e, V01); time.sleep(1.1); tagged(e); imp(e, NEW)
check("locally edited note is skipped by 'If newer', tag kept", has_tag(e) and notes(e)[KN][0][4] == "" and arrived(e, [KN]))
imp(e, NEW, update_notes=1)
check("'Always' fills the edited note", arrived(e))
print("INFO local tag kept after 'Always':", has_tag(e))

o = fresh(); imp(o, ORIG); study(o); before = state(o); old = notes(o)
imp(o, NEW, merge_notetypes=True, update_notetypes=1, update_notes=1)
now = notes(o)
check("upgrade from studied original (merge + Always): cards and review log identical, media arrive", state(o) == before and has_media(o))
check("upgrade from original (merge + Always): 718 notes, GUIDs kept, all readings arrive",
      set(now) == set(old) and all(len(v[0]) == 8 for v in now.values()) and arrived(o))

# original -> v0.1 by merge (keeps the EN to JP template) -> this release
def chained():
    s = fresh(); imp(s, ORIG); study(s); imp(s, V01, merge_notetypes=True, update_notetypes=1); return s
s = chained(); before = state(s)
imp(s, NEW, merge_notetypes=True, update_notetypes=1, update_notes=1)
check("original -> v0.1 -> this release (merge + Always): all readings arrive, cards and review log identical", arrived(s) and state(s) == before)
s = chained(); imp(s, NEW)
print("INFO same path with default options: readings present on", sum(bool(v[0][3]) for v in notes(s).values()), "notes")
s = fresh(); imp(s, V01); study(s); before = state(s)
imp(s, NEW, merge_notetypes=True, update_notetypes=1, update_notes=1)
check("clean v0.1 with the same recommended settings: all readings arrive, cards and review log identical", arrived(s) and state(s) == before)
# learner already on the previous release
s = fresh(); imp(s, PREV); study(s); before = state(s); time.sleep(1.1); imp(s, NEW)
check("studied previous release (defaults): audio arrives, cards and review log identical", arrived(s) and has_media(s) and state(s) == before and len(before[1]) == 5)
for label, kw in (("recommended settings", dict(merge_notetypes=True, update_notetypes=1, update_notes=1)), ("defaults", {})):
    s = chained(); imp(s, PREV, merge_notetypes=True, update_notetypes=1, update_notes=1); before = state(s); imp(s, NEW, **kw)
    n = sum(bool(v[0][4]) for v in notes(s).values())
    if kw: check(f"original -> previous -> new ({label}): enrichment arrives, cards and review log identical", arrived(s) and state(s) == before)
    else: print(f"INFO original -> previous -> new ({label}): sentences present on {n} of {len(done)} notes")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(not all(results))
