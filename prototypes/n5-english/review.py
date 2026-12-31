"""Apply one review file with an audit trail. Usage: python review.py BATCH FILE [recovered|reviewed]
Lines: no|expression|field|new|reason|evidence      field 'hv' sets the reading and clears the flag (same value = clear only)
       Q|no|expression|field|question               adds to review_queue.tsv
BATCH is 1-29 (25 notes each). The batch is marked done after its file is applied."""
import csv, json, os, sys
import lock
from checks import marked, on_target
batch, path = int(sys.argv[1]), sys.argv[2]; source = sys.argv[3] if len(sys.argv) > 3 else 'reviewed'
def read(p): 
    r = csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'); return r.fieldnames, list(r)
def write(p, fields, rows):
    with open(p + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fields, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    os.replace(p + '.tmp', p)
CF = 'batch no guid expression field old new reason evidence source'.split(); QF = 'batch no guid expression field question'.split()
fields, rows = read('vocabulary.tsv')
log = read('corrections.tsv')[1] if os.path.exists('corrections.tsv') else []
queue = read('review_queue.tsv')[1] if os.path.exists('review_queue.tsv') else []
n0, touched = len(log), set()
for line in open(path, encoding='utf-8'):
    p = line.rstrip('\n').split('|')
    if not line.strip(): continue
    q = p[0] == 'Q'; p = p[1:] if q else p
    no = int(p[0]); r = rows[no - 1]
    assert (batch - 1) * 25 < no <= batch * 25 and r['expression'] == p[1], f'wrong note: {line} -> {r["expression"]}'
    if q:
        queue.append(dict(zip(QF, [batch, no, r['guid'], p[1], p[2], p[3]]))); continue
    field, new, reason, ev = p[2:6]
    if field == 'hv':
        sets = [('sino_vietnamese', new), ('hv_candidate', ''), ('hv_status', 'filled'), ('hv_note', '')]
    else:
        assert field in ('expression', 'reading', 'meaning', 'example_ja', 'example_en'), field
        sets = [(field, new)]
    for k, v in sets:
        if r[k] == v: continue
        log.append(dict(zip(CF, [batch, no, r['guid'], p[1], k, r[k], v, reason, ev, source])))
        r[k] = v
        if k.startswith('example') or k in ('expression', 'reading'): touched.add(no - 1)
for i in touched:
    r = rows[i]; assert marked(r['example_ja']) and marked(r['example_en']) and on_target(r), r['expression']
lk = lock.load()
for i in touched: lk.pop(rows[i]['guid'], None)
json.dump(lk, open(lock.PATH, 'w'), indent=0)
write('vocabulary.tsv', fields, rows); lock.add({r['guid']: r for r in rows})
write('corrections.tsv', CF, log); write('review_queue.tsv', QF, queue)
P = json.load(open('PROGRESS.json', encoding='utf-8'))
R = P.setdefault('review', {'batch_status': {}})
assert source == 'amend' or str(batch) not in R['batch_status'], 'batch already reviewed'
R['batch_status'].setdefault(str(batch), source)
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'batch {batch}: {len(log) - n0} field changes ({source})')
