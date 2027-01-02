"""Render canonical grammar entries to Anki note fields and evaluate card templates."""
from __future__ import annotations

import html
import re
from typing import Any

FIELD_NAMES = [
    "grammar_id",
    "pattern_ja",
    "front_label_ja",
    "reading_ja",
    "meaning_en",
    "meaning_vi",
    "formation_html",
    "explanation_html",
    "restrictions_html",
    "examples_html",
    "related_html",
    "example_audio",
    "jlpt_level",
    "minna_lesson",
    "register",
    "cloze_prompt_ja",
    "production_prompt_en",
    "production_prompt_vi",
]

REGISTER_LABELS = {
    "polite": "Polite",
    "plain": "Plain",
    "polite_and_plain": "Polite / Plain",
    "polite_formal": "Formal polite",
    "honorific": "Honorific",
    "humble": "Humble",
    "casual": "Casual",
}


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _format_formations(items: list[dict[str, str]]) -> str:
    if not items:
        return ""
    parts = ['<ul class="formula-list">']
    for item in items:
        parts.append('<li class="formula-item">')
        parts.append(f'<div class="formula-pos">{_esc(item["pos"])}</div>')
        parts.append(f'<div class="formula-rule" lang="ja">{_esc(item["rule"])}</div>')
        if item.get("note_en"):
            parts.append(f'<div class="note-en" lang="en">{_esc(item["note_en"])}</div>')
        if item.get("note_vi"):
            parts.append(f'<div class="note-vi" lang="vi">{_esc(item["note_vi"])}</div>')
        parts.append("</li>")
    parts.append("</ul>")
    return "".join(parts)


def _format_explanation(entry: dict[str, Any]) -> str:
    parts = []
    if entry.get("explanation_en"):
        parts.append(f'<p class="usage-en" lang="en">{_esc(entry["explanation_en"])}</p>')
    if entry.get("explanation_vi"):
        parts.append(f'<p class="usage-vi" lang="vi">{_esc(entry["explanation_vi"])}</p>')
    if entry.get("usage_conditions_en"):
        parts.append(f'<p class="cond-en" lang="en"><strong>When to use:</strong> {_esc(entry["usage_conditions_en"])}</p>')
    if entry.get("usage_conditions_vi"):
        parts.append(f'<p class="cond-vi" lang="vi"><strong>Khi nào dùng:</strong> {_esc(entry["usage_conditions_vi"])}</p>')
    return "".join(parts)


def _format_restrictions(entry: dict[str, Any]) -> str:
    parts = []
    if entry.get("restrictions_en") or entry.get("restrictions_vi"):
        parts.append('<div class="restriction-box">')
        if entry.get("restrictions_en"):
            parts.append(f'<div class="note-en" lang="en">{_esc(entry["restrictions_en"])}</div>')
        if entry.get("restrictions_vi"):
            parts.append(f'<div class="note-vi" lang="vi">{_esc(entry["restrictions_vi"])}</div>')
        parts.append("</div>")
    mistakes = entry.get("common_mistakes") or []
    if mistakes:
        parts.append('<ul class="mistake-list">')
        for m in mistakes:
            parts.append('<li class="mistake-item">')
            parts.append(
                f'<div><span class="wrong-ja" lang="ja">{_esc(m["wrong_ja"])}</span>'
                f' → <span class="correct-ja" lang="ja">{_esc(m["correct_ja"])}</span></div>'
            )
            parts.append(f'<div class="note-en" lang="en">{_esc(m["note_en"])}</div>')
            parts.append(f'<div class="note-vi" lang="vi">{_esc(m["note_vi"])}</div>')
            parts.append("</li>")
        parts.append("</ul>")
    return "".join(parts)


def _format_examples(examples: list[dict[str, str]]) -> str:
    if not examples:
        return ""
    parts = []
    for ex in examples:
        parts.append('<div class="example-item">')
        # Preserve inline <ruby> / <rt> markup when authors include furigana; escape otherwise
        ja_html = ex["ja"] if "<ruby>" in ex["ja"] else _esc(ex["ja"])
        parts.append(f'<div class="example-ja" lang="ja">{ja_html}</div>')
        parts.append(f'<div class="example-en" lang="en">{_esc(ex["en"])}</div>')
        parts.append(f'<div class="example-vi" lang="vi">{_esc(ex["vi"])}</div>')
        if ex.get("audio"):
            src = _esc(ex["audio"])
            parts.append(f'<audio controls preload="none" src="{src}"></audio>')
        parts.append("</div>")
    return "".join(parts)


def _format_related(entry: dict[str, Any], lookup: dict[str, dict[str, Any]]) -> str:
    parts = []
    related = entry.get("related_grammar_ids") or []
    contrasting = entry.get("contrasting_grammar_ids") or []
    if related or contrasting:
        parts.append('<ul class="related-list">')
        for gid in related:
            ref = lookup.get(gid)
            label = f'{ref["pattern_ja"]} (L{ref["minna_lesson"]:02d})' if ref else gid
            parts.append(f'<li class="related-item"><span class="related-tag">Related</span><span lang="ja">{_esc(label)}</span></li>')
        for gid in contrasting:
            ref = lookup.get(gid)
            label = f'{ref["pattern_ja"]} (L{ref["minna_lesson"]:02d})' if ref else gid
            parts.append(f'<li class="related-item"><span class="related-tag">Contrast</span><span lang="ja">{_esc(label)}</span></li>')
        parts.append("</ul>")
    if entry.get("contrast_notes_en"):
        parts.append(f'<p class="note-en" lang="en">{_esc(entry["contrast_notes_en"])}</p>')
    if entry.get("contrast_notes_vi"):
        parts.append(f'<p class="note-vi" lang="vi">{_esc(entry["contrast_notes_vi"])}</p>')
    return "".join(parts)


def entry_to_fields(entry: dict[str, Any], lookup: dict[str, dict[str, Any]]) -> dict[str, str]:
    slots = entry.get("future_card_slots") or {}
    audio_items = [ex["audio"] for ex in entry.get("examples", []) if ex.get("audio")]
    audio_html = "".join(
        f'<audio controls preload="none" src="{_esc(a)}"></audio>' for a in audio_items
    )
    return {
        "grammar_id": entry["grammar_id"],
        "pattern_ja": entry["pattern_ja"],
        "front_label_ja": entry.get("front_label_ja", ""),
        "reading_ja": entry.get("reading_ja", ""),
        "meaning_en": entry["meaning_en"],
        "meaning_vi": entry["meaning_vi"],
        "formation_html": _format_formations(entry.get("formations", [])),
        "explanation_html": _format_explanation(entry),
        "restrictions_html": _format_restrictions(entry),
        "examples_html": _format_examples(entry.get("examples", [])),
        "related_html": _format_related(entry, lookup),
        "example_audio": audio_html,
        "jlpt_level": f'JLPT {entry["jlpt_estimate"]}',
        "minna_lesson": f'Minna L{entry["minna_lesson"]:02d}',
        "register": REGISTER_LABELS.get(entry.get("register", ""), entry.get("register", "")),
        "cloze_prompt_ja": slots.get("cloze_prompt_ja", ""),
        "production_prompt_en": slots.get("production_prompt_en", ""),
        "production_prompt_vi": slots.get("production_prompt_vi", ""),
    }


def entry_to_tags(entry: dict[str, Any], inventory_entry: dict[str, Any] | None = None) -> list[str]:
    tags = [
        f'jlpt::{entry["jlpt_estimate"].lower()}',
        f'minna::l{entry["minna_lesson"]:02d}',
        f'register::{entry["register"]}',
        f'status::{entry["editorial_status"]}',
    ]
    for sec in entry.get("secondary_lessons", []):
        tags.append(f"minna_secondary::l{sec:02d}")
    if inventory_entry and inventory_entry.get("category"):
        tags.append(f'category::{inventory_entry["category"]}')
    return tags


_SECTION_RE = re.compile(r"\{\{([#^])([a-zA-Z0-9_]+)\}\}(.*?)\{\{/\2\}\}", re.DOTALL)
_VAR_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")


def render_template(template: str, fields: dict[str, str]) -> str:
    """Minimal Anki-compatible Mustache subset for automated rendering tests."""
    prev = None
    out = template
    while out != prev:
        prev = out

        def _repl(match: re.Match[str]) -> str:
            sigil, name, body = match.group(1), match.group(2), match.group(3)
            filled = bool((fields.get(name) or "").strip())
            if sigil == "#":
                return body if filled else ""
            return "" if filled else body

        out = _SECTION_RE.sub(_repl, out)
    return _VAR_RE.sub(lambda m: fields.get(m.group(1), ""), out)
