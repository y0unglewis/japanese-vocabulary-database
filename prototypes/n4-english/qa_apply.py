"""Usage: python qa_apply.py qa/batch_NN.py : unlock any sentence the batch corrects, run qa.py, re-lock."""
import json, subprocess, sys
import lock
from common import rows
ns = {}; exec(open(sys.argv[1], encoding='utf-8').read(), ns)
R = rows(); changed = {}
for (no, field), (new, reason, _) in ns['FIX'].items():
    if field.startswith('example_') and R[no - 1][field] != new: changed.setdefault(no, {})[field] = (new, reason)
if changed:
    lk = lock.load()
    with open('example_revisions.tsv', 'a', encoding='utf-8') as log:
        for no, fields in changed.items():
            r = R[no - 1]; lk.pop(r['guid'], None)
            new = [fields.get(k, (r[k], ''))[0] for k in ('example_ja', 'example_en')]
            why = '; '.join(v[1] for v in fields.values())
            log.write('\t'.join([r['guid'], r['expression'], r['example_ja'], r['example_en'], *new, f'{why} (v0.4.0 QA batch {ns["BATCH"]})']) + '\n')
    json.dump(lk, open('examples_lock.json', 'w'), indent=0)
subprocess.run([sys.executable, 'qa.py', sys.argv[1]], check=True)
subprocess.run([sys.executable, 'lock.py', 'add'], check=True)
