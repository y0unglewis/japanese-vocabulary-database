"""Guard for completed example sentences. examples_lock.json maps GUID -> hash of (example_ja, example_en).
Every script that writes or ships vocabulary.tsv calls verify(). To correct a sentence on purpose:
edit the TSV, delete that GUID from the lock, run `python lock.py add`."""
import csv, hashlib, json, os, sys
PATH = 'examples_lock.json'
def digest(r): return hashlib.sha256(f"{r['example_ja']}\t{r['example_en']}".encode()).hexdigest()[:20]
def load(): return json.load(open(PATH)) if os.path.exists(PATH) else {}
def verify(rows):
    """rows: {guid: row}. Fails if any locked sentence is missing or different."""
    bad = [g for g, h in load().items() if g not in rows or digest(rows[g]) != h]
    assert not bad, f'completed example sentences changed or lost: {len(bad)} e.g. {bad[:3]}'
def add(rows):
    verify(rows); lk = load()
    lk.update({g: digest(r) for g, r in rows.items() if r['example_ja'] and r['example_en']})
    with open(PATH + '.tmp', 'w') as fh: json.dump(lk, fh, indent=0)
    os.replace(PATH + '.tmp', PATH)
if __name__ == '__main__' and sys.argv[1:] == ['add']:
    add({r['guid']: r for r in csv.DictReader(open('vocabulary.tsv', encoding='utf-8'), delimiter='\t')})
