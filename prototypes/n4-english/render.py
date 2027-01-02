"""Render cards from an APKG in Chromium at phone and desktop widths (needs playwright). Usage: python render.py APKG OUTDIR"""
import re, sys
from common import *
from playwright.sync_api import sync_playwright
col = fresh(); imp(col, sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def page(body): return ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body class="card">'
                        + re.sub(r'\[anki:play:\w:\d+\]', '▶', body) + '</body>')
cards = [col.get_card(i) for i in col.db.list('select id from cards order by id')]
picks = ['踏む', '召し上がる', '堅; 硬; 固い', 'ごらんになる', 'パート (タイム)']
with sync_playwright() as p:
    b = p.chromium.launch()
    for width in (390, 1000):
        pg = b.new_page(viewport={'width': width, 'height': 300}); over = []
        for c in cards:
            for body in (c.question(), c.answer()):
                pg.set_content(page(body))
                if pg.evaluate('document.documentElement.scrollWidth > innerWidth'): over.append(c.note()['expression'])
        print(f'width {width}: {len(cards)} fronts and {len(cards)} backs, horizontal overflow: {over or "none"}')
        for i, w in enumerate(picks):
            c = next(c for c in cards if c.note()['expression'] == w)
            for side, body in (('front', c.question()), ('back', c.answer())):
                pg.set_content(page(body)); pg.screenshot(path=f'{out}/{width}_{i}_{side}.png')
    b.close()
