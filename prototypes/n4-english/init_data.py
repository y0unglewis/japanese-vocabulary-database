"""One-time: create templates/ from the accepted N5 package and vocabulary.tsv from the N4 source.
Never overwrites vocabulary.tsv."""
from common import *
os.makedirs('templates', exist_ok=True)
col = fresh(); imp(col, C['n5_reference_apkg']); nt = col.models.get(MID); col.close()
json.dump(nt, open('templates/notetype.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for name, text in (('front.html', nt['tmpls'][0]['qfmt']), ('back.html', nt['tmpls'][0]['afmt']), ('style.css', nt['css'])):
    open('templates/' + name, 'w', encoding='utf-8', newline='').write(text)
if not os.path.exists('vocabulary.tsv'):
    write_tsv('vocabulary.tsv', COLS, [dict(dict.fromkeys(COLS, ''), guid=g, expression=f[0], reading=f[1], meaning=f[2],
                                            tags=t.strip()) for _, g, f, t in source_notes(C['source_apkg'])])
    print('vocabulary.tsv created')
