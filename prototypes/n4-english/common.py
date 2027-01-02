"""Shared settings and helpers. Run every script from the checkpoint folder. Needs: pip install anki==26.11"""
import csv, json, os, re, tempfile, zipfile
C = json.load(open('config.json', encoding='utf-8'))
MID = C['note_type_id']
FIELDS = 'expression reading meaning sino_vietnamese example_ja example_en expression_audio example_audio'.split()
LEXICAL, ENRICH = FIELDS[:3], FIELDS[3:]
COLS = 'guid expression reading meaning tags sino_vietnamese hv_candidate hv_status hv_note example_ja example_en expression_audio example_audio'.split()
def fresh():
    from anki.collection import Collection
    return Collection(os.path.join(tempfile.mkdtemp(), 'c.anki2'))
def imp(col, path, merge=False, notes=0, types=0, **kw):
    """notes / types: 0 = update if newer (Anki default), 1 = always."""
    from anki.collection import ImportAnkiPackageRequest, ImportAnkiPackageOptions
    return col.import_anki_package(ImportAnkiPackageRequest(package_path=os.path.abspath(path),
        options=ImportAnkiPackageOptions(merge_notetypes=merge, update_notes=notes, update_notetypes=types, **kw)))
def rows():
    with open('vocabulary.tsv', encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))
def write_tsv(path, fields, data):
    with open(path + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fields, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(data)
    os.replace(path + '.tmp', path)
def source_notes(path):
    """(note id, guid, [fields], tags) in deck order, read through Anki."""
    col = fresh(); imp(col, path)
    out = [(i, g, f.split('\x1f'), t) for i, g, f, t in col.db.all('select id,guid,flds,tags from notes order by id')]
    col.close(); return out
