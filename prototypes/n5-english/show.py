"""Print notes of the given batches, flagging expression/reading pairs JMdict does not list. Usage: python show.py 1 2"""
import csv, re, sys
from jamdict import Jamdict
jam = Jamdict()
R = list(csv.DictReader(open('vocabulary.tsv', encoding='utf-8'), delimiter='\t'))
def ok(e, rd):
    for x in re.split('[;；]', e):
        x = x.strip().strip('～〜')
        for y in re.split('[;；]', rd):
            y = y.strip().strip('～〜')
            for en in jam.lookup(x, strict_lookup=True, lookup_chars=False, lookup_ne=False).entries:
                if y in [k.text for k in en.kana_forms]: return True
    return False
for b in map(int, sys.argv[1:]):
    for i in range((b-1)*25, min(b*25, 718)):
        r = R[i]
        f = '' if ok(r['expression'], r['reading']) else ' !DICT'
        rd = '' if r['reading'] == r['expression'] else r['reading']
        hv = r['sino_vietnamese'] + ('*' if r['hv_status'] != 'filled' and r['sino_vietnamese'] else '')
        u = lambda s: s.replace('<u>', '[').replace('</u>', ']')
        print(f"{i+1}|{r['expression']}|{rd}|{r['meaning']}|{hv}|{u(r['example_ja'])}|{u(r['example_en'])}{f}")
