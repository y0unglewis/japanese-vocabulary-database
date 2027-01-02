"""Linguistic QA v0.4.0. Usage: python qa.py qa/batch_NN.py
The batch file defines ORDER (note numbers reviewed), FIX {(no, field): (new, reason, evidence)} and QUEUE {no: note}.
Saves vocabulary.tsv, corrections.tsv, review_queue.tsv and PROGRESS.json after every 25 notes. Safe to rerun."""
import csv, json, os, sys
import lock, checks
from common import COLS, rows, write_tsv
CCOLS = 'batch no guid expression field old_value new_value reason evidence'.split()
QCOLS = 'kind guid expression reading card_value candidate note'.split()
def read(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')) if os.path.exists(p) else []
ns = {}; exec(open(sys.argv[1], encoding='utf-8').read(), ns)
ORDER, FIX, QUEUE, RESOLVED, BATCH = ns['ORDER'], ns['FIX'], ns['QUEUE'], ns['RESOLVED'], ns['BATCH']
assert 0 < len(ORDER) == len(set(ORDER)) <= 100 and {n for n, _ in FIX} | set(QUEUE) | set(RESOLVED) <= set(ORDER)
data = rows(); corr = read('corrections.tsv'); queue = read('review_queue.tsv')
P = json.load(open('PROGRESS.json', encoding='utf-8'))
L = P.get('linguistic_review') or dict(reviewed_guids=[], pending_guids=[r['guid'] for r in data])
for start in range(0, len(ORDER), 25):
    for no in ORDER[start:start + 25]:
        r = data[no - 1]
        for (n, field), (new, reason, evidence) in FIX.items():
            if n != no or r[field] == new: continue
            corr.append(dict(batch=BATCH, no=no, guid=r['guid'], expression=r['expression'], field=field, old_value=r[field],
                             new_value=new, reason=reason, evidence=evidence))
            r[field] = new
            if field == 'sino_vietnamese': r.update(hv_candidate='', hv_status='filled', hv_note='')
        if no in RESOLVED: queue = [q for q in queue if q['guid'] != r['guid']]
        if no in QUEUE and not any(q['guid'] == r['guid'] and q['note'] == QUEUE[no] for q in queue):
            queue.append(dict(kind='qa_uncertain', guid=r['guid'], expression=r['expression'], reading=r['reading'],
                              card_value=r['sino_vietnamese'], candidate='', note=QUEUE[no]))
        assert checks.marked(r['example_ja']) and checks.marked(r['example_en']), (no, 'underline')
        if not checks.on_target(r): print('underline target to check by eye:', no, r['expression'], r['example_ja'])
        if r['guid'] not in L['reviewed_guids']: L['reviewed_guids'].append(r['guid'])
    lock.verify({r['guid']: r for r in data})
    done = set(L['reviewed_guids']); L['pending_guids'] = [r['guid'] for r in data if r['guid'] not in done]
    write_tsv('vocabulary.tsv', COLS, data); write_tsv('corrections.tsv', CCOLS, corr); write_tsv('review_queue.tsv', QCOLS, queue)
    P['linguistic_review'] = L
    P['coverage'].update(linguistic_review=len(done), sino_filled=sum(bool(r['sino_vietnamese']) for r in data),
                         held_blank=sum(r['hv_status'] == 'review_blank' for r in data))
    P['version'] = f'0.4.0-qa-{len(done)}'
    P['next_task'] = P['next_pending'] = 'Linguistic QA: next 100 unreviewed notes (linguistic_review.pending_guids).'
    json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', len(done))
print('corrections', len(corr), 'queue', len(queue))
