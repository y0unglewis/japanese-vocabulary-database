"""Generate 100% offline desktop and mobile HTML card previews for Ocean & Ember Grammar v0.1.0."""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import load_n5_entries
from render_fields import entry_to_fields, render_template

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
TPL_DIR = ROOT / "templates"

PREVIEW_GROUPS = [
    ("Basic sentence patterns (L01)", ["oe-grm-001", "oe-grm-002"]),
    ("Particles (L01-L10)", ["oe-grm-004", "oe-grm-020", "oe-grm-030", "oe-grm-050"]),
    ("Adjectives & Comparisons (L08-L12)", ["oe-grm-038", "oe-grm-062"]),
    ("Verb conjugation & て-form (L04-L14)", ["oe-grm-021", "oe-grm-068", "oe-grm-071"]),
    ("Permission & Experience (L15-L19 promoted)", ["oe-grm-072", "oe-grm-091"]),
    ("Plain forms & Quotes (L20-L22)", ["oe-grm-094", "oe-grm-098", "oe-grm-103"]),
    ("When, Giving/Receiving & Conditionals (L23-L25)", ["oe-grm-108", "oe-grm-114", "oe-grm-115"]),
    ("N4 QA Fixture preview", ["oe-grm-124", "oe-grm-160", "oe-grm-171", "oe-grm-183"]),
]


def _load_all_entries() -> tuple[dict[str, dict], dict[str, dict]]:
    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}
    entries: dict[str, dict] = {}
    for e in load_n5_entries():
        entries[e["grammar_id"]] = e
    qa_path = DATA_DIR / "qa_fixture.json"
    if qa_path.exists():
        for e in json.loads(qa_path.read_text(encoding="utf-8"))["entries"]:
            entries[e["grammar_id"]] = e
    return inv_lookup, entries


def _render_page(title: str, viewport_width: str, cards_html: str, css: str, nav_html: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
{css}
body {{
  margin: 0;
  padding: 20px;
  background: #04101a;
  color: #f1f7fb;
  font-family: system-ui, -apple-system, "Yu Gothic", "Hiragino Kaku Gothic ProN", sans-serif;
}}
.preview-header {{
  max-width: 1100px;
  margin: 0 auto 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #294857;
  text-align: left;
}}
.preview-header h1 {{ margin: 0 0 6px; font-size: 1.35rem; color: #fff6ed; }}
.preview-header p {{ margin: 0; color: #bbcfda; font-size: 0.9rem; }}
.preview-nav a {{ color: #ffc399; margin-right: 16px; font-size: 0.9rem; text-decoration: none; }}
.preview-nav a:hover {{ text-decoration: underline; }}
.group-heading {{
  max-width: 1100px;
  margin: 28px auto 12px;
  color: #ffb788;
  font-size: 1rem;
  letter-spacing: .04em;
  text-align: left;
  border-left: 3px solid #ff9a62;
  padding-left: 10px;
}}
.entry-meta {{
  max-width: 1100px;
  margin: 12px auto 6px;
  color: #bbcfda;
  font-size: 0.85rem;
  text-align: left;
}}
.pair-grid {{
  max-width: 1100px;
  margin: 0 auto 24px;
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  justify-content: flex-start;
}}
.frame {{
  box-sizing: border-box;
  width: {viewport_width};
  max-width: 100%;
  border: 1px solid #355469;
  border-radius: 12px;
  overflow: hidden;
  background: #071a2a;
}}
.frame-label {{
  padding: 6px 12px;
  background: #0b2233;
  color: #ffd0b2;
  font-size: 0.75rem;
  letter-spacing: .08em;
  text-transform: uppercase;
  text-align: left;
  border-bottom: 1px solid #294857;
}}
</style>
</head>
<body>
<div class="preview-header">
  <h1>{html.escape(title)}</h1>
  <p>Ocean &amp; Ember JLPT Grammar v0.1.0 &mdash; offline preview (no external fonts, JS, or network requests).</p>
  <div class="preview-nav">{nav_html}</div>
</div>
{cards_html}
</body>
</html>
"""


def build_previews(out_dir: Path) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    inv_lookup, entries = _load_all_entries()
    front_tpl = (TPL_DIR / "front.html").read_text(encoding="utf-8")
    back_tpl = (TPL_DIR / "back.html").read_text(encoding="utf-8")
    css = (TPL_DIR / "style.css").read_text(encoding="utf-8")

    sections: list[str] = []
    summary_rows: list[str] = []
    for group_name, gids in PREVIEW_GROUPS:
        sections.append(f'<h2 class="group-heading">{html.escape(group_name)}</h2>')
        for gid in gids:
            entry = entries[gid]
            fields = entry_to_fields(entry, inv_lookup)
            f_html = render_template(front_tpl, fields)
            b_html = render_template(back_tpl, fields)
            tag = "QA Fixture" if entry["editorial_status"].startswith("qa_fixture") else "Pilot"
            meta = f"{gid} · Minna L{entry['minna_lesson']:02d} ({entry['jlpt_estimate']}) · {tag} · GUID: {entry['guid']}"
            sections.append(f'<div class="entry-meta">{html.escape(meta)}</div>')
            sections.append(
                '<div class="pair-grid">'
                f'<div class="frame"><div class="frame-label">Front</div><div class="card">{f_html}</div></div>'
                f'<div class="frame"><div class="frame-label">Back</div><div class="card">{b_html}</div></div>'
                '</div>'
            )
            summary_rows.append(
                f"<tr><td>{html.escape(group_name)}</td><td>{html.escape(gid)}</td>"
                f"<td>L{entry['minna_lesson']:02d} ({entry['jlpt_estimate']})</td>"
                f"<td>{html.escape(entry['pattern_ja'])}</td>"
                f"<td>{html.escape(tag)}</td></tr>"
            )

    cards_html = "\n".join(sections)
    nav_desktop = '<a href="index.html">Index</a><a href="mobile_preview.html">Mobile (390px)</a>'
    nav_mobile = '<a href="index.html">Index</a><a href="desktop_preview.html">Desktop (900px)</a>'

    desktop_path = out_dir / "desktop_preview.html"
    mobile_path = out_dir / "mobile_preview.html"
    index_path = out_dir / "index.html"

    desktop_path.write_text(
        _render_page("Grammar Previews — Desktop (900px)", "900px", cards_html, css, nav_desktop),
        encoding="utf-8",
    )
    mobile_path.write_text(
        _render_page("Grammar Previews — Mobile (390px)", "390px", cards_html, css, nav_mobile),
        encoding="utf-8",
    )

    index_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ocean &amp; Ember Grammar v0.1.0 — Preview Index</title>
<style>
body {{ margin: 0; padding: 28px; background: #071a2a; color: #f1f7fb; font-family: system-ui, sans-serif; }}
main {{ max-width: 860px; margin: 0 auto; }}
h1 {{ color: #fff6ed; margin-top: 0; }}
.links {{ display: flex; gap: 16px; margin: 18px 0 26px; }}
.links a {{ display: inline-block; padding: 10px 18px; border-radius: 8px; background: #0f2a3e; border: 1px solid #ff9a62; color: #ffd0b2; text-decoration: none; font-weight: 600; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
th, td {{ padding: 8px 10px; border-bottom: 1px solid #294857; text-align: left; }}
th {{ color: #ffb788; }}
</style>
</head>
<body>
<main>
  <h1>Ocean &amp; Ember JLPT Grammar v0.1.0 — Card Previews</h1>
  <p>Offline rendered previews of 11 representative cards across all 7 required categories (zero external fonts, JS, or network requests).</p>
  <div class="links">
    <a href="desktop_preview.html">Open Desktop Preview (900px)</a>
    <a href="mobile_preview.html">Open Mobile Preview (390px)</a>
  </div>
  <table>
    <thead><tr><th>Category</th><th>ID</th><th>Lesson</th><th>Pattern</th><th>Set</th></tr></thead>
    <tbody>{"".join(summary_rows)}</tbody>
  </table>
</main>
</body>
</html>
"""
    index_path.write_text(index_html, encoding="utf-8")
    return {"index": index_path, "desktop": desktop_path, "mobile": mobile_path}


def main() -> int:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
        r"C:\Users\LEWIS\.gemini\antigravity\scratch\grammar-checkpoints\v0.1.0\previews"
    )
    paths = build_previews(out_dir)
    for key, p in paths.items():
        print(f"Wrote {key}: {p} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
