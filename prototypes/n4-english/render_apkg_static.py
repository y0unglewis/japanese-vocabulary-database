"""Render every card from the APKG's own template, CSS and fields in Chromium, without Anki.
Field substitution is simplified (no Anki filters, TTS drawn as a symbol). Usage: python render_apkg_static.py APKG OUTDIR"""
import json, os, re, sqlite3, sys, tempfile, zipfile
from common import C, FIELDS
from playwright.sync_api import sync_playwright
d = tempfile.mkdtemp(); zipfile.ZipFile(sys.argv[1]).extract('collection.anki21', d); db = sqlite3.connect(os.path.join(d, 'collection.anki21'))
nt = json.loads(db.execute('select models from col').fetchone()[0])[str(C['note_type_id'])]
data = [dict(zip(FIELDS, f.split('\x1f'))) for (f,) in db.execute('select flds from notes order by id')]
def fill(t, r):
    t = re.sub(r'\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}', lambda m: fill(m[2], r) if r[m[1]] else '', t, flags=re.S)
    t = re.sub(r'\{\{\^(\w+)\}\}(.*?)\{\{/\1\}\}', lambda m: '' if r[m[1]] else fill(m[2], r), t, flags=re.S)
    t = re.sub(r'\{\{tts [^}]*\}\}', '▶', t)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: r[m[1]], t)
page = lambda body: f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>{nt["css"]}</style><body class="card">{body}</body>'
out = sys.argv[2]; os.makedirs(out, exist_ok=True); failed = False
with sync_playwright() as p:
    b = p.chromium.launch()
    for width in (390, 1000):
        pg = b.new_page(viewport={'width': width, 'height': 300}); over, wrong = [], []
        for r in data:
            for side, key in (('front', 'qfmt'), ('back', 'afmt')):
                html = fill(nt['tmpls'][0][key], r); assert '{{' not in html
                pg.set_content(page(html))
                s = pg.evaluate('({o: document.documentElement.scrollWidth > innerWidth, t: document.body.innerText.trim(), u: document.querySelectorAll("u").length, s: !!document.querySelector(".sino")})')
                if s['o']: over.append(r['expression'])
                if side == 'front' and (s['t'] != r['expression'] or s['u'] or s['s']): wrong.append(r['expression'])
                if side == 'back' and (s['u'] != 2 or s['s'] != bool(r['sino_vietnamese']) or r['meaning'] not in s['t']): wrong.append(r['expression'])
        failed |= bool(over or wrong)
        print(f'width {width}: {len(data)} fronts and {len(data)} backs, horizontal overflow: {over or "none"}; content mismatches: {wrong or "none"}')
        for i, w in enumerate(('建て', '以上', '優しい', '回る、回す')):
            r = next(x for x in data if x['expression'] == w)
            pg.set_content(page(fill(nt['tmpls'][0]['afmt'], r))); pg.screenshot(path=f'{out}/{width}_{i}_back.png', full_page=True)
    b.close()
sys.exit(1 if failed else 0)
