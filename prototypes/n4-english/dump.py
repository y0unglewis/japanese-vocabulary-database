import json, sys
from common import rows
P = json.load(open('PROGRESS.json', encoding='utf-8')); d = {r['guid']: r for r in rows()}
done = len(P['examples']['processed_guids']) + len(P['examples']['held_guids'])
for i, g in enumerate(P['examples']['pending_guids'][:int(sys.argv[1])], done + 1):
    r = d[g]; print(f"{i}|{r['expression']}|{'' if r['reading'] == r['expression'] else r['reading']}|{r['meaning']}")
