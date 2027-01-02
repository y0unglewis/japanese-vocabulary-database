"""Writes overlap_n4_n5.tsv, overlap_report.md (N4 vs accepted N5) and source_issues.tsv. Flags only; nothing is changed or merged."""
import collections, csv, re
from common import *
def read(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
def forms(s):
    s = re.sub(r'[(（][^)）]*[)）]', '', s)
    return {x.strip().lstrip('～〜').strip() for x in re.split(r'[;；、]', s)} - {''}
def toks(m): return set(re.findall(r'[a-z]{3,}', m.lower())) - {'the', 'and', 'for', 'with'}
n4, n5 = rows(), read('ref_n5/vocabulary.tsv')
out = []
guid_overlap = {r['guid'] for r in n4} & {r['guid'] for r in n5}
for scope, a, b in (('N4-N5', n4, n5), ('within-N4', n4, n4)):
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if scope == 'within-N4' and j <= i: continue
            se, sr = bool(forms(x['expression']) & forms(y['expression'])), bool(forms(x['reading']) & forms(y['reading']))
            if not (se or sr): continue
            if se and sr: cat = 'duplicate, same meaning text' if x['meaning'].lower() == y['meaning'].lower() else 'same expression and reading, meaning differs'
            elif se: cat = 'homograph (same writing, different reading)' if x['reading'] and y['reading'] else 'same writing, a reading is empty'
            else: cat = 'same reading, related meaning (possible spelling variant)' if toks(x['meaning']) & toks(y['meaning']) else 'homophone (same reading only)'
            out.append(dict(scope=scope, category=cat, a_guid=x['guid'], a_expression=x['expression'], a_reading=x['reading'], a_meaning=x['meaning'],
                            b_guid=y['guid'], b_expression=y['expression'], b_reading=y['reading'], b_meaning=y['meaning']))
cols = 'scope category a_guid a_expression a_reading a_meaning b_guid b_expression b_reading b_meaning'.split()
write_tsv('overlap_n4_n5.tsv', cols, out)
count = collections.Counter((r['scope'], r['category']) for r in out)
md = ['# Cross-level overlap report (N4 source vs accepted N5 v0.6.0)', '',
      f'N4 notes: {len(n4)}. N5 notes: {len(n5)}. **Shared GUIDs: {len(guid_overlap)}.** Nothing was deleted or merged.',
      'In overlap_n4_n5.tsv, side a is N4; side b is N5 (scope N4-N5) or another N4 note (scope within-N4).',
      'Forms are compared after splitting `;` / `、` alternatives and dropping `～` and parentheses. Categories are heuristic.', '',
      '| Scope | Category | Pairs |', '|---|---|---|'] + [f'| {s} | {c} | {n} |' for (s, c), n in sorted(count.items())]
for title, test in (('Duplicates (same expression and reading)', lambda c: c.startswith('duplicate') or c.startswith('same expression')),
                    ('Homographs', lambda c: c.startswith('homograph') or c.startswith('same writing'))):
    md += ['', f'## {title}', '']
    md += [f"- [{r['scope']}] {r['a_expression']} ({r['a_reading']}) “{r['a_meaning']}” / {r['b_expression']} ({r['b_reading']}) “{r['b_meaning']}”"
           for r in out if test(r['category'])] or ['None.']
open('overlap_report.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')

issues = []
def flag(r, issue): issues.append(dict(guid=r['guid'], expression=r['expression'], reading=r['reading'], meaning=r['meaning'], issue=issue, handling='kept as in source'))
kata = lambda s: ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in s)
for r in n4:
    e, rd = r['expression'], r['reading']
    if not rd: flag(r, 'empty reading (no reading line or text-to-speech on the card)')
    elif re.search(r'[\u3400-\u9fff]', rd): flag(r, 'reading contains Kanji (reading and expression fields look swapped)')
    elif not re.search(r'[\u3400-\u9fff々]', e) and re.search(r'[\u3400-\u9fff]', rd): flag(r, 'kana expression with Kanji reading')
    elif not re.search(r'[\u3400-\u9fff々0-9０-９]', e) and kata(e) != kata(rd): flag(r, 'kana expression and reading differ')
    if rd and len(re.split(r'[;；、]', e)) != len(re.split(r'[;；、]', rd)): flag(r, 'different number of alternatives in expression and reading')
    if any(s.count('(') != s.count(')') or s.count('（') != s.count('）') for s in (e, rd, r['meaning'])): flag(r, 'unbalanced parentheses')
    if any(s != s.strip() or '  ' in s for s in (e, rd, r['meaning'])): flag(r, 'stray whitespace')
write_tsv('source_issues.tsv', 'guid expression reading meaning issue handling'.split(), issues)
print('overlap pairs', dict(count), 'shared GUIDs', len(guid_overlap)); print('source issues', len(issues))
for i in issues: print('  ', i['expression'], '|', i['reading'], '|', i['issue'])
