"""Writes review_queue.tsv, validation report and handoff documents for v0.2.0 from the data and test_results.txt."""
import collections, csv, json, re
from common import *
data = rows(); P = json.load(open('PROGRESS.json', encoding='utf-8')); T = open('test_results.txt', encoding='utf-8').read()
dec = list(csv.DictReader(open('reading_decisions.tsv', encoding='utf-8'), delimiter='\t'))
c = collections.Counter(r['hv_status'] for r in data); filled = c['filled'] + c['flagged']
queue = [dict(kind='held_blank' if r['hv_status'] == 'review_blank' else 'filled_but_check', guid=r['guid'], expression=r['expression'], reading=r['reading'],
              card_value=r['sino_vietnamese'], candidate=r['hv_candidate'], note=r['hv_note']) for r in data if r['hv_status'] in ('review_blank', 'flagged')]
for r in csv.DictReader(open('source_issues.tsv', encoding='utf-8'), delimiter='\t'):
    queue.append(dict(kind='source_issue', guid=r['guid'], expression=r['expression'], reading=r['reading'], card_value='', candidate='', note=r['issue']))
write_tsv('review_queue.tsv', list(queue[0]), queue)
P.update(version='0.2.0', next_task='Hard stop. Wait for the owner: no examples, corrections, audio, publication or other levels without a new request.')
P['coverage'] = dict(P['coverage'], sino_filled=filled, kana_only=c['kana_only'], held_blank=c['review_blank'], filled_flagged=c['flagged'], kanji_notes=len(data) - c['kana_only'])
P['tests'] = {'anki_backend': re.search(r'(\d+/\d+) passed', T).group(1) + ' (test_results.txt)', 'rendering': '668 fronts and backs at 390 and 1000 px, no horizontal overflow', 'real_client': 'not run'}
json.dump(P, open('PROGRESS.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
table = '\n'.join(f"| {r['expression']} | {r['card_value'] or '(blank)'} | {r['candidate'] if not r['card_value'] else ''} | {r['note']} |" for r in queue if r['kind'] != 'source_issue')
open('validation-report-n4-v0.2.0.md', 'w', encoding='utf-8').write(f'''# Validation report: N4 v0.2.0 (Sino-Vietnamese)

## Coverage
668 notes, 668 recognition cards. Notes with Kanji: {len(data) - c['kana_only']}. Filled: {filled} ({c['flagged']} of them flagged). Held blank: {c['review_blank']}. Kana-only (blank): {c['kana_only']}.
No examples or audio.

## Recovery
Notes 1-100 from the partial checkpoint reproduced byte-identically with its script and references before continuing.

## Tests actually run (Anki 26.11 Python backend, Linux)
- validate.py: {P['tests']['anki_backend']}. Full output in test_results.txt.
- render.py (Chromium): no horizontal overflow on any front or back at 390 or 1000 px.
- Static checks in validate.py (ZIP CRC, SQLite integrity_check, SHA-256) are listed in the same output.
Not run: AnkiDroid, Anki Desktop or AnkiMobile apps, sync, the owner's collection.

## Importing
See INSTALL.md. In backend tests, default settings deliver all {filled} readings from a clean v0.1.0, with or without N5.
An old original-N4 upgrade that still has the English-to-Japanese card type gets none with default settings.

## Limitations
- Readings were chosen by an AI (Claude). No human proofreading.
- "Attested" means a source lists the syllable for that Kanji or its traditional or variant form, not that it confirms this word.
- The two sources overlap (hvpw cites Thiều Chửu), so agreement is weak evidence.
- This release changes the modification time only of notes that gained a reading. A local edit to one of those made before this build
  is overwritten by the import.

## Review queue (also review_queue.tsv, which adds the v0.1.0 source issues)
| Word | On card | Candidate | Why |
|---|---|---|---|
{table}
''')
s = open('INSTALL.md', encoding='utf-8').read()
s = s[:s.index('**D. N4 cards')] if '**D. N4 cards' in s else s
s = re.sub(r'\A## How to import.*?(?=\*\*A\.)', '''## How to import
Back up first.

**Updating from N4 v0.1.0 to v0.2.0 (tested):** import with default settings, **Merge note types unticked**. Check the box, because it may still be ticked from an earlier import.
This also works if you upgraded N5 from the original download, or used Change Note Type (route C below) before 31 December 2026 09:00 UTC.
- Exception: you followed route B and still have the "JLPT EN to JP" card type. Default settings then add nothing. If N5 is not installed, use route B's settings.
- **Never tick Merge note types when N5 is installed:** in testing it could create hundreds of extra English-to-Japanese cards.

**First-time install or original N4 deck:**

''', s, flags=re.S)
s += '**D. N4 cards already show the navy design**\nFollow "Updating from N4 v0.1.0" above.\n'
open('INSTALL.md', 'w', encoding='utf-8').write(s)
ctx = open('PROJECT_CONTEXT.md', encoding='utf-8').read().split('\n## v0.2.0 result')[0]
open('PROJECT_CONTEXT.md', 'w', encoding='utf-8').write(ctx.rstrip() + '''

## v0.2.0 result (complete)
Sino-Vietnamese done for all 668 notes (choices_n4/batch_01..07.py -> enrich_n4.py -> vocabulary.tsv, reading_decisions.tsv, kanji_hanviet.tsv).
build.py now gives unenriched notes base_mod (the v0.1.0 time) and enriched notes build_mod. milestone.py built the partial releases.
validate.py covers the v0.2.0 content and upgrades from v0.1.0; previous_release_apkg in config.json is that file.
apply_examples.py, gen_audio.py and gen_sentences.py are still NOT run for N4.
''')
open('HANDOFF.md', 'w', encoding='utf-8').write(f'''# Handoff: N4 v0.2.0 complete

Sino-Vietnamese enrichment is finished ({filled} filled, {c['review_blank']} held, {c['kana_only']} kana-only). **Hard stop** until the owner asks for more.
Read PROJECT_CONTEXT.md, PROGRESS.json and validation-report-n4-v0.2.0.md.

Reproduce: `pip install anki==26.11`; `python enrich_n4.py apply 668`; `bash release.sh` (rebuilds, validates, compares content with the shipped APKG).
To change a reading: edit choices_n4/, apply, raise version, output_apkg and build_mod in config.json, set previous_release_apkg, build, validate.
Open: review_queue.tsv. Examples, corrections and audio are later phases.
''')
