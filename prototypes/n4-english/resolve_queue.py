"""Close review-queue items where a source supports it (v0.4.0, after 668/668). Safe to rerun."""
import csv, json
import lock
from common import COLS, rows, write_tsv
CCOLS = 'batch no guid expression field old_value new_value reason evidence'.split()
QCOLS = 'kind guid expression reading card_value candidate note'.split()
read = lambda p: list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
HV = 'https://hvdic.thivien.net/'
# no: (field, new value, reason, evidence)
FIX = {
 14: ('meaning', 'as expected, as I thought; after all; still', '"absolutely" is not a sense of やはり/やっぱり', 'https://jisho.org/search/やっぱり (as expected; after all; too; still; all the same)'),
 125: ('meaning', '~ storied (building); -built, as in 一戸建て (detached house)', '"separate housing" was unclear', 'https://www.tkgje.jp/entries/02000/02455_date.html (建て: -storied; detached, as in 一戸建て)'),
 173: ('sino_vietnamese', 'TRỤ SỞ', 'compound reading of 住所', 'Wiktionary: trụ sở is the Sino-Vietnamese word from 住所 (https://kaweah.freedombox.rocks/kiwix/wiktionary_en_all_maxi_2023-04/tr%E1%BB%A5_s%E1%BB%9F, mirror); Thiều Chửu gives 住 trụ'),
 421: ('sino_vietnamese', 'THẬP PHẦN', 'compound reading of 十分; "thập phân" means decimal', HV + 'hv/th%E1%BA%ADp%20ph%E1%BA%A7n (十分: thập phần, thập phân listed second)'),
}
ACCEPT = {  # no: evidence for keeping the current value
 'CJT@S-rGcq': 'DAO kept: ' + HV + 'hv/dao lists 揺 dao [diêu]; 搖動 dao động',
 'FzA7odIzvp': 'VỊ TĂNG kept: 噌 = tăng at ' + HV + 'hv/t%C4%83ng and https://vi.wiktionary.org/wiki/t%C4%83ng (also tằng)',
 'IpR-(E.>}{': 'TI kept: Thiều Chửu says 糸 is used today for 絲 (ti)',
 'tgSB[Csamk': 'THÂU XUẤT kept: Thiều Chửu, entry 輸, gives the compound thâu xuất 輸出',
}
OPEN = {  # expression: why it stays open
 '噛む': 'open: GIẢO kept. romajidesu and the local hvpw list give giảo, the latter lists nhai for 嚙; independence of the two not established',
 '気分': 'open: KHÍ PHÂN kept. 分 reads phân, phần or phận; no dictionary entry for the compound 氣分 found',
 '随分': 'open: TÙY PHÂN kept. Sense "according to one\'s lot" suggests phận, but no compound entry found and sources differ on the Chinese tone',
 '大分': 'open: ĐẠI PHÂN kept. phần or phận are both plausible; no compound entry found',
 '匂い': 'open: blank. 匂 is a Japanese-made Kanji with no listed Sino-Vietnamese reading',
 '込む': 'open: blank. 込 is a Japanese-made Kanji with no listed Sino-Vietnamese reading',
}
# 輸入: a dictionary lists the compound as du nhập
data = rows(); corr = read('corrections.tsv'); queue = read('review_queue.tsv')
n_imp = next(i + 1 for i, r in enumerate(data) if r['expression'] == '輸入')
FIX[n_imp] = ('sino_vietnamese', 'DU NHẬP', 'compound reading of 輸入', HV + 'hv/nh%E1%BA%ADp (compound list: du nhập 輸入)')
closed = set()
for no, (field, new, reason, ev) in FIX.items():
    r = data[no - 1]; closed.add(r['guid'])
    if r[field] != new:
        corr.append(dict(batch='R', no=no, guid=r['guid'], expression=r['expression'], field=field, old_value=r[field], new_value=new, reason=reason, evidence=ev))
        r[field] = new
        if field == 'sino_vietnamese': r.update(hv_candidate='', hv_status='filled', hv_note='')
by = {r['guid']: r for r in data}
for g, ev in ACCEPT.items():
    if g in by and any(q['guid'] == g for q in queue):
        closed.add(g); by[g].update(hv_note='', hv_candidate='', hv_status='filled')
        with open('queue_resolutions.tsv', 'a', encoding='utf-8') as fh: fh.write(f'{g}\t{by[g]["expression"]}\taccepted\t{ev}\n')
for q in queue:
    if q['guid'] in closed and q['guid'] not in ACCEPT:
        no = next(i + 1 for i, r in enumerate(data) if r['guid'] == q['guid'])
        with open('queue_resolutions.tsv', 'a', encoding='utf-8') as fh: fh.write(f'{q["guid"]}\t{q["expression"]}\tcorrected\t{FIX[no][3]}\n')
queue = [q for q in queue if q['guid'] not in closed]
for q in queue:
    assert q['expression'] in OPEN, q['expression']
    q['note'] = OPEN[q['expression']]
lock.verify(by)
write_tsv('vocabulary.tsv', COLS, data); write_tsv('corrections.tsv', CCOLS, corr); write_tsv('review_queue.tsv', QCOLS, queue)
P = json.load(open('PROGRESS.json', encoding='utf-8'))
P['coverage'].update(sino_filled=sum(bool(r['sino_vietnamese']) for r in data), held_blank=sum(r['hv_status'] == 'review_blank' for r in data))
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('corrections', len(corr), 'open', len(queue), 'closed', len(closed))
