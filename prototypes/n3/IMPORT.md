# Import Ocean & Ember N3 into Anki

The v0.1.0 handoff contains `prototype/Ocean_Ember_N3_Prototype.tsv` and the templates in `templates/anki/ocean-and-ember/`. The 50 notes contain AI-reviewed meanings and original examples with Japanese, English and Vietnamese fields.

1. In Anki Desktop, use a new profile for the prototype. Open **Tools → Manage Note Types** and add a type based on **Basic**. Name it `Ocean & Ember N3 Prototype`.
2. In **Fields**, rename and add fields in this order. Keep `Expression` first.

   `Expression`, `Reading`, `English`, `Vietnamese`, `POS`, `VerbGroup`, `Transitivity`, `ExampleJA`, `ExampleEN`, `ExampleVI`, `Usage`, `Source`, `KanaOptIn`

3. In **Cards**, rename the first type **Kanji Recognition**. Paste `kanji-front.html` into Front Template, `back.html` into Back Template and `style.css` into Styling. Add **Kana Recognition** as the second card type and paste `kana-front.html` into its front. Use the same back and styling.
4. Create or select the deck `JLPT N3 Ocean & Ember Prototype`. Open **File → Import** and select the TSV. Keep tab separation and HTML enabled. Confirm the named note type and deck. The file headers map the first column as the Anki GUID and the last column as Tags. Map the content fields by name. Leave `KanaOptIn` unmapped.
5. On a fresh import, expect **50 notes and 50 Kanji Recognition cards**. For automatic corpus order, set new card insertion to sequential and gathering to ascending position. Keep display order by order gathered. Use the Browser to edit a note and set `KanaOptIn` to `yes` to add its second recognition card.

## Update and playback

Back up your collection before the first update on a study profile. Import a future TSV with the same note type and **Update** for existing notes. Keep the GUID mapping and leave `KanaOptIn` unmapped. Edits to the gloss, example or priority can reuse the same identity. Existing review scheduling and the local Kana choice are retained. Anki's documentation describes GUID-based updates. [Text import manual](https://docs.ankiweb.net/manual/importing/text-files)

The back of each card has native `ja_JP` TTS for the isolated reading and example sentence. Install or enable a Japanese voice in the operating system if Anki has no Japanese voice available. Playback comes from the local voice. The prototype ships no recordings. [Anki TTS manual](https://docs.ankiweb.net/manual/templates/fields)

The Anki 25.09.2 backend test confirmed the import, GUID-keyed field update, unchanged due dates and FSRS state, and Kana preference preservation. Desktop appearance and TTS playback still require hands-on verification.
