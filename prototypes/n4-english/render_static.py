"""Layout check without Anki: fills templates/*.html with a minimal field substitution and renders in Chromium.
Not Anki's renderer (no TTS, no filters). Usage: python render_static.py OUTDIR"""
import os, re, sys
from common import rows, FIELDS
from playwright.sync_api import sync_playwright
T = {s: open(f'templates/{s}.html', encoding='utf-8').read() for s in ('front', 'back')}
css = open('templates/style.css', encoding='utf-8').read()
def fill(t, r):
    t = re.sub(r'\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}', lambda m: fill(m[2], r) if r[m[1]] else '', t, flags=re.S)
    t = re.sub(r'\{\{\^(\w+)\}\}(.*?)\{\{/\1\}\}', lambda m: '' if r[m[1]] else fill(m[2], r), t, flags=re.S)
    t = re.sub(r'\{\{tts [^}]*\}\}', '▶', t)
    return re.sub(r'\{\{(\w+)\}\}', lambda m: r[m[1]], t)
def page(body): return f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>{css}</style><body class="card">{body}</body>'
data = rows(); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for width in (390, 1000):
        pg = b.new_page(viewport={'width': width, 'height': 300}); over = []
        for r in data:
            for side in ('front', 'back'):
                html = fill(T[side], r); assert '{{' not in html
                pg.set_content(page(html))
                if pg.evaluate('document.documentElement.scrollWidth > innerWidth'): over.append(r['expression'])
        print(f'width {width}: {len(data)} fronts and {len(data)} backs, horizontal overflow: {over or "none"}')
        longest = max(data, key=lambda r: len(r['meaning']) + len(r['example_en']))
        for i, r in enumerate([longest] + [x for x in data if x['expression'] in ('中学校', 'いくら～ても')]):
            pg.set_content(page(fill(T['back'], r))); pg.screenshot(path=f'{out}/{width}_{i}_back.png', full_page=True)
    b.close()
