"""Write sentence_review_focus.tsv: sentences whose reading needs a close look. Runs with or without sentence_readings.tsv.
Flags are hints only; every sentence reading still has to be read."""
import re
import gen_audio as G
import gen_sentences as S
RISK = [('number/counter', r'[0-9０-９一二三四五六七八九十百千万億]'), ('date word', r'今日|明日|昨日|今朝|一日|二十日|大人'),
        ('homograph', r'方|上手|下手|人気|市場|辛|角|空[いくき]|開[いくき]|止め|行っ|入っ|間|何|君|様|家|町|月|日')]
readings = {x['guid']: x for x in S.read(S.READ)}; out = []
for no, r in enumerate(G.notes(), 1):
    t = S.plain(r['example_ja']); why = [k for k, p in RISK if re.search(p, t)]
    said = readings.get(r['guid'], {}).get('reading', '')
    if said:
        flat = G.norm(said.replace(' ', '').replace('、', ''))
        stems = [G.norm(v)[:-1] or G.norm(v) for v in G.variants(r['reading'])]
        if not any(s in flat for s in stems): why.insert(0, 'TARGET READING NOT FOUND')
    if why: out.append(dict(no=no, guid=r['guid'], expression=r['expression'], word_reading=r['reading'], sentence=t, engine_reading=said, why=', '.join(why)))
S.write('sentence_review_focus.tsv', ['no', 'guid', 'expression', 'word_reading', 'sentence', 'engine_reading', 'why'], out)
print('flagged', len(out), '| target not found', sum('TARGET' in o['why'] for o in out), '| engine readings present:', len(readings))
