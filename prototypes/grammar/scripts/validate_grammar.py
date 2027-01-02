"""Validate canonical grammar inventory, datasets, templates, and coverage matrix."""
from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ids import (
    assert_no_vocab_collisions,
    make_card_id,
    make_guid,
    make_note_id,
)
from render_fields import FIELD_NAMES, entry_to_fields, render_template

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
TPL_DIR = ROOT / "templates"

REQUIRED_KEYS = {
    "grammar_id",
    "guid",
    "jlpt_estimate",
    "minna_lesson",
    "secondary_lessons",
    "pattern_ja",
    "front_label_ja",
    "reading_ja",
    "meaning_en",
    "meaning_vi",
    "formations",
    "explanation_en",
    "explanation_vi",
    "usage_conditions_en",
    "usage_conditions_vi",
    "restrictions_en",
    "restrictions_vi",
    "register",
    "related_grammar_ids",
    "contrasting_grammar_ids",
    "contrast_notes_en",
    "contrast_notes_vi",
    "common_mistakes",
    "examples",
    "source_evidence",
    "attribution",
    "editorial_status",
    "revision",
    "future_card_slots",
}

VALID_REGISTERS = {
    "polite",
    "plain",
    "polite_and_plain",
    "polite_formal",
    "honorific",
    "humble",
    "casual",
}

VALID_STATUSES = {
    "draft",
    "ai_authored_pending_human_qa",
    "qa_fixture_pending_human_qa",
    "human_reviewed",
    "accepted",
}

GID_RE = re.compile(r"^oe-grm-[0-9]{3}$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
VI_DIACRITIC_RE = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]",
    re.IGNORECASE,
)


def validate_inventory(inv_data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    entries = inv_data.get("entries", [])
    if len(entries) != 227:
        errors.append(f"Expected 227 inventory entries, got {len(entries)}")
    seen_ids: set[str] = set()
    seen_guids: set[str] = set()
    seen_surface_keys: dict[tuple[int, str, str], str] = {}

    for e in entries:
        gid = e["grammar_id"]
        if not GID_RE.match(gid):
            errors.append(f"Invalid grammar_id: {gid}")
        if gid in seen_ids:
            errors.append(f"Duplicate grammar_id in inventory: {gid}")
        seen_ids.add(gid)

        expected_guid = make_guid(gid)
        if e["guid"] != expected_guid:
            errors.append(f"{gid}: guid mismatch ({e['guid']} != {expected_guid})")
        if e["guid"] in seen_guids:
            errors.append(f"Duplicate guid in inventory: {e['guid']}")
        seen_guids.add(e["guid"])

        lesson = e["minna_lesson"]
        if not (1 <= lesson <= 50):
            errors.append(f"{gid}: lesson out of range: {lesson}")
        expected_jlpt = "N5" if lesson <= 25 else "N4"
        if e["jlpt_estimate"] != expected_jlpt:
            errors.append(f"{gid}: jlpt_estimate {e['jlpt_estimate']} != {expected_jlpt} for L{lesson}")

        pat = e["pattern_ja"]
        lbl = e.get("front_label_ja", "")
        if pat != unicodedata.normalize("NFC", pat):
            errors.append(f"{gid}: pattern_ja not NFC normalized")
        if VI_DIACRITIC_RE.search(pat) or VI_DIACRITIC_RE.search(lbl):
            errors.append(f"{gid}: Vietnamese diacritic found in front text: {pat!r} / {lbl!r}")

        dup_key = (lesson, pat, lbl)
        if dup_key in seen_surface_keys:
            errors.append(f"Duplicate pattern key {dup_key} shared by {seen_surface_keys[dup_key]} and {gid}")
        seen_surface_keys[dup_key] = gid

    return errors


def validate_coverage_matrix(inv_data: dict[str, Any], matrix_path: Path) -> list[str]:
    errors: list[str] = []
    with matrix_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len(rows) != 50:
        errors.append(f"Expected 50 rows in coverage_matrix.tsv, got {len(rows)}")
        return errors
    entries = inv_data["entries"]
    for row in rows:
        lesson = int(row["lesson"])
        items = [e for e in entries if e["minna_lesson"] == lesson]
        if int(row["inventory_count"]) != len(items):
            errors.append(f"L{lesson:02d}: coverage matrix count {row['inventory_count']} != {len(items)}")
        pilot_c = sum(1 for e in items if e["implementation_status"] == "pilot_ready")
        qa_c = sum(1 for e in items if e["implementation_status"] == "qa_fixture")
        if int(row["pilot_implemented"]) != pilot_c:
            errors.append(f"L{lesson:02d}: pilot_implemented mismatch")
        if int(row["qa_fixture_count"]) != qa_c:
            errors.append(f"L{lesson:02d}: qa_fixture_count mismatch")
        if "n5_implemented" in row:
            n5_c = sum(1 for e in items if e["implementation_status"] in ("pilot_ready", "implemented_n5"))
            if int(row["n5_implemented"]) != n5_c:
                errors.append(f"L{lesson:02d}: n5_implemented mismatch ({row['n5_implemented']} != {n5_c})")
    return errors


def validate_entries(
    entries: list[dict[str, Any]],
    inv_lookup: dict[str, dict[str, Any]],
    dataset_name: str,
) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_guids: set[str] = set()
    seen_nids: set[int] = set()
    seen_cids: set[int] = set()
    seen_dup_keys: set[tuple[str, str]] = set()

    front_tpl = (TPL_DIR / "front.html").read_text(encoding="utf-8")
    back_tpl = (TPL_DIR / "back.html").read_text(encoding="utf-8")

    for e in entries:
        gid = e.get("grammar_id", "<missing>")
        keys = set(e.keys())
        missing = REQUIRED_KEYS - keys
        extra = keys - REQUIRED_KEYS
        if missing:
            errors.append(f"[{dataset_name}] {gid}: missing keys {sorted(missing)}")
        if extra:
            errors.append(f"[{dataset_name}] {gid}: extra keys {sorted(extra)}")

        if gid not in inv_lookup:
            errors.append(f"[{dataset_name}] {gid}: not in canonical inventory.json")
        if gid in seen_ids:
            errors.append(f"[{dataset_name}] duplicate grammar_id: {gid}")
        seen_ids.add(gid)

        expected_guid = make_guid(gid)
        if e.get("guid") != expected_guid:
            errors.append(f"[{dataset_name}] {gid}: guid {e.get('guid')} != {expected_guid}")
        if e.get("guid") in seen_guids:
            errors.append(f"[{dataset_name}] duplicate guid: {e.get('guid')}")
        seen_guids.add(e.get("guid", ""))

        nid = make_note_id(gid)
        cid = make_card_id(gid, 0)
        if nid in seen_nids or cid in seen_cids:
            errors.append(f"[{dataset_name}] {gid}: note/card ID collision")
        seen_nids.add(nid)
        seen_cids.add(cid)

        lesson = e.get("minna_lesson", 0)
        if not (1 <= lesson <= 50):
            errors.append(f"[{dataset_name}] {gid}: invalid minna_lesson {lesson}")
        expected_jlpt = "N5" if lesson <= 25 else "N4"
        if e.get("jlpt_estimate") != expected_jlpt:
            errors.append(f"[{dataset_name}] {gid}: jlpt_estimate mismatch")
        if gid in inv_lookup and inv_lookup[gid]["minna_lesson"] != lesson:
            errors.append(f"[{dataset_name}] {gid}: lesson differs from inventory")

        pat = e.get("pattern_ja", "")
        lbl = e.get("front_label_ja", "")
        if not pat.strip() or pat != unicodedata.normalize("NFC", pat):
            errors.append(f"[{dataset_name}] {gid}: empty or non-NFC pattern_ja")
        if VI_DIACRITIC_RE.search(pat) or VI_DIACRITIC_RE.search(lbl):
            errors.append(f"[{dataset_name}] {gid}: Vietnamese text in front field")

        dup_key = (pat, lbl)
        if dup_key in seen_dup_keys:
            errors.append(f"[{dataset_name}] {gid}: duplicate (pattern_ja, front_label_ja)={dup_key}")
        seen_dup_keys.add(dup_key)

        for req_str in ("meaning_en", "meaning_vi", "explanation_en", "explanation_vi", "attribution"):
            val = e.get(req_str, "")
            if not isinstance(val, str) or not val.strip():
                errors.append(f"[{dataset_name}] {gid}: empty {req_str}")

        if e.get("register") not in VALID_REGISTERS:
            errors.append(f"[{dataset_name}] {gid}: invalid register {e.get('register')}")
        if e.get("editorial_status") not in VALID_STATUSES:
            errors.append(f"[{dataset_name}] {gid}: invalid editorial_status {e.get('editorial_status')}")

        formations = e.get("formations", [])
        if not formations:
            errors.append(f"[{dataset_name}] {gid}: must have >= 1 formation rule")
        for idx, fm in enumerate(formations):
            if not fm.get("pos", "").strip() or not fm.get("rule", "").strip():
                errors.append(f"[{dataset_name}] {gid}: formation[{idx}] missing pos/rule")

        examples = e.get("examples", [])
        if not (2 <= len(examples) <= 4):
            errors.append(f"[{dataset_name}] {gid}: expected 2-4 examples, got {len(examples)}")
        for idx, ex in enumerate(examples):
            for col in ("ja", "en", "vi"):
                if not ex.get(col, "").strip():
                    errors.append(f"[{dataset_name}] {gid}: example[{idx}] missing {col}")

        for idx, m in enumerate(e.get("common_mistakes", [])):
            wrong = m.get("wrong_ja", "")
            if re.search(r"[（(][^）)]*[A-Za-z][^）)]*[）)]", wrong):
                errors.append(f"[{dataset_name}] {gid}: common_mistakes[{idx}].wrong_ja contains ASCII meta-text: {wrong!r}")

        for ref_list_name in ("related_grammar_ids", "contrasting_grammar_ids"):
            for ref_id in e.get(ref_list_name, []):
                if ref_id not in inv_lookup:
                    errors.append(f"[{dataset_name}] {gid}: unknown {ref_list_name} ref {ref_id}")
                if ref_id == gid:
                    errors.append(f"[{dataset_name}] {gid}: self-reference in {ref_list_name}")

        rev = e.get("revision", {})
        if not DATE_RE.match(rev.get("updated_at", "")):
            errors.append(f"[{dataset_name}] {gid}: invalid revision.updated_at")

        # Rendering & answer-leakage checks
        fields = entry_to_fields(e, inv_lookup)
        front_html = render_template(front_tpl, fields)
        back_html = render_template(back_tpl, fields)
        if e["meaning_en"] in front_html or e["meaning_vi"] in front_html:
            errors.append(f"[{dataset_name}] {gid}: meaning leaked onto card front")
        if e["examples"][0]["ja"] in front_html:
            errors.append(f"[{dataset_name}] {gid}: example sentence leaked onto card front")
        if not fields["example_audio"] and "block-audio" in back_html:
            errors.append(f"[{dataset_name}] {gid}: empty audio section rendered on back")
        if "{{" in front_html or "{{" in back_html:
            errors.append(f"[{dataset_name}] {gid}: unrendered template placeholder")

    return errors


def main() -> int:
    errors: list[str] = []
    assert_no_vocab_collisions()

    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    errors.extend(validate_inventory(inv))
    errors.extend(validate_coverage_matrix(inv, DATA_DIR / "coverage_matrix.tsv"))

    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}

    batch_files = (
        "pilot_l01_l05.json",
        "n5_l06_l10.json",
        "n5_l11_l15.json",
        "n5_l16_l20.json",
        "n5_l21_l25.json",
        "qa_fixture.json",
    )
    global_ids: dict[str, str] = {}
    global_guids: dict[str, str] = {}
    global_nids: dict[int, str] = {}
    global_cids: dict[int, str] = {}
    for fname in batch_files:
        path = DATA_DIR / fname
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            errors.extend(validate_entries(data["entries"], inv_lookup, fname))
            for e in data["entries"]:
                gid = e["grammar_id"]
                guid = e["guid"]
                nid = make_note_id(gid)
                cid = make_card_id(gid, 0)
                if gid in global_ids:
                    errors.append(f"Global duplicate grammar_id {gid} in {global_ids[gid]} and {fname}")
                if guid in global_guids:
                    errors.append(f"Global duplicate guid {guid} in {global_guids[guid]} and {fname}")
                if nid in global_nids:
                    errors.append(f"Global duplicate note_id {nid} in {global_nids[nid]} and {fname}")
                if cid in global_cids:
                    errors.append(f"Global duplicate card_id {cid} in {global_cids[cid]} and {fname}")
                global_ids[gid] = fname
                global_guids[guid] = fname
                global_nids[nid] = fname
                global_cids[cid] = fname

    nt = json.loads((TPL_DIR / "notetype.json").read_text(encoding="utf-8"))
    nt_fields = [f["name"] for f in nt["flds"]]
    if nt_fields != FIELD_NAMES:
        errors.append(f"notetype.json fields {nt_fields} != FIELD_NAMES {FIELD_NAMES}")
    if len(nt["tmpls"]) != 1:
        errors.append(f"Expected exactly 1 card template in v0.1.0, got {len(nt['tmpls'])}")

    if errors:
        for err in errors:
            print("FAIL:", err)
        return 1
    print("PASS: inventory, coverage_matrix, templates, IDs, and authored datasets validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
