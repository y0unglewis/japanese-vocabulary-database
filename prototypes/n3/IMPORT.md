# Ocean & Ember N3 v0.1.1 · Anki import

The prototype contains 50 AI-reviewed notes with JP, EN and VI examples. Fresh imports start with 50 Kanji Recognition cards. Kana Recognition and Listening Recognition are opt-in.

## Fresh profile

1. In Anki Desktop, create a disposable profile with **File → Switch Profile → Add**. Import `Ocean_Ember_N3_v0.1.1.apkg` with **File → Import**. The package includes the deck, note type, templates, stable note GUIDs and 50 default cards.
2. Open **Browse** and check the deck `JLPT N3 Ocean & Ember Prototype`. Use the native Japanese voice installed in the operating system to test playback.
3. For a note whose written expression differs from its reading, set `KanaOptIn` to `yes` to create its Kana card. The three notes わざわざ, あいにく and ついでに already display their readings on the default front. For a Listening card, set `ListeningOptIn` to `yes`. The Listening front plays the isolated reading with native `ja_JP` TTS. An optional Vietnamese context cue distinguishes homophones and the written form and reading are displayed on the back.

## Update a v0.1.0 prototype using the TSV

Work on a backup copy of the profile first. Use the existing `Ocean & Ember N3 Prototype` note type and deck. The existing Kanji and Kana card types must retain positions 1 and 2.

1. In **Tools → Manage Note Types → Fields**, add `ContextCue` and `KanaEligible` before `KanaOptIn`. Append `LegacyKanaKeep` and `ListeningOptIn` after `KanaOptIn`. Use this field order.

   `Expression`, `Reading`, `English`, `Vietnamese`, `POS`, `VerbGroup`, `Transitivity`, `ExampleJA`, `ExampleEN`, `ExampleVI`, `Usage`, `Source`, `ContextCue`, `KanaEligible`, `KanaOptIn`, `LegacyKanaKeep`, `ListeningOptIn`.

2. In the Browser's **Cards** view, check whether any of わざわざ, あいにく or ついでに already has a **Kana Recognition** card. For those existing cards only, set the note's `LegacyKanaKeep` to `yes` before replacing templates. This preserves the existing card and its schedule. Leave the note's own `KanaOptIn` preference as it was.
3. Import `prototype/Ocean_Ember_N3_Prototype.tsv` from the ZIP or the separately delivered TSV. Choose **Update** for existing notes, the original note type and the original deck. Keep tab separation and HTML enabled. Confirm the first column maps to the Anki GUID and the last to Tags. Check `ContextCue` and `KanaEligible` map to their namesake fields. Leave `KanaOptIn`, `LegacyKanaKeep` and `ListeningOptIn` unmapped.
4. In **Cards**, paste the new `kanji-front.html` and `kana-front.html` into the two existing Front Templates. Add **Listening Recognition** as card type 3 and use `listening-front.html` for its front. All three use `back.html` and `style.css` from `templates/anki/ocean-and-ember/`. Verify card identities, review dates and playback in the backup profile.

The TSV is the update mechanism. The APKG is a fresh-profile export. Anki 25.9.2 backend tests cover fresh imports, GUID-keyed updates, review logs and FSRS preservation, eligible and legacy Kana cards, and audio-tag generation. Desktop rendering and actual Japanese TTS playback still require hands-on verification. [Anki text import](https://docs.ankiweb.net/manual/importing/text-files) · [Native TTS](https://docs.ankiweb.net/manual/templates/fields)
