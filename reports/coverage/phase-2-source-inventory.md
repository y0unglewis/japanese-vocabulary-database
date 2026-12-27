# Source inventory and licensing audit

Checked 9 December 2026. The [source manifest](../../sources/manifest.json) pins the captured bytes, archive and pack versions, scope, attribution and admission checks.

| Source | Snapshot | Admission and rights |
|---|---|---|
| [OpenJLPT](https://github.com/evanclan/OpenJLPT/blob/0d1d3410bec90bd4098a7c72de820543cb4f707c/NOTICE.md) | 0.3.0, uploaded ZIP, 7,811 vocabulary rows | Staging. CC BY-SA 4.0 for the derived vocabulary with upstream Waller, JMdict and Tatoeba credits. Retain the Tatoeba sentence links and original text terms on eligible examples. |
| [Open Anki JLPT Decks](https://github.com/jamsinclair/open-anki-jlpt-decks/tree/1ad66734417aca9dbcca6b2d5ee440cb13ab3ba0) | 0.1.1, uploaded ZIP, 8,131 rows | Comparison only. The repository includes MIT and cites chyyran and Tanos. Individual deck corrections and legacy textbook tags need further provenance review before sharing deck text or tags. |
| [Bebop Chrome extension](https://chromewebstore.google.com/detail/bebop-learn-japanese-in-e/glamllcbkkgkcakmokkjhieodfgmbgic) | Official Store CRX 0.1.39, collection 0.1.2, five audited packs | Staging. The handoff uses lexical data corroborated by the CC BY-SA web list, factual source pointers and examples with verified attribution fields. The package also contains software, illustrations, fonts and separate example terms. |
| [Bebop web](https://bebopjapanese.com/words) | Five level lists captured 9 December | Corroboration. The site links the methodology for levels and gives CC BY-SA 4.0 credits for meanings. The captured `robots.txt` allowed these routes. The public site footer and privacy/support pages yielded no separate restrictive terms governing collection of the licensed list. |
| [Bebop research v1.0](https://bebopjapanese.com/jlpt-word-list) | 26 September 2026, reported 13,881 N5–N1 entries and 8,086 in the research-only N1+ tier | Reference. The list is CC BY-SA 4.0. The methodology and public search interface supplied context. A complete release CSV, JSON, SQLite or equivalent with underlying decisions and exam counts remains unavailable. |

The Store package came from Google's public Chrome update channel. Its own `content/collections.json` lists the JSON member hash, size, count and version for each pack. The matching provenance file includes a Bebop v1.0 word-list notice, JMdict/EDRDG, Tanos and source-specific example notices. Acquisition treated the CRX as data and read the vocabulary JSON and attribution. The official website search interface offers a per-query JSON API. The versioned Store packs provided the bulk vocabulary data used here.

The public website and captured extension each contain 13,901 entries at N5–N1. The extension also declares 320 cards at N1+ and that tier is outside this audit. The [coverage audit](phase-2-coverage.md) lists the earlier research counts alongside the captured inventory.

## Supporting sources

| Source | Finding and scope |
|---|---|
| [Jonathan Waller / Tanos](https://www.tanos.co.uk/jlpt/sharing/) | The author offers freely posted material under CC BY and leaves the license version unspecified. Both baseline sets inherit its level evidence, along with part of Bebop's card classification. |
| [EDRDG / JMdict](https://www.edrdg.org/edrdg/licence.html) | CC BY-SA 4.0 with attribution. OpenJLPT metadata uses the 29 September 2026 dictionary build and the Bebop snapshot points to the 20 July 2026 English build. The pinned 9 December dictionary provides reading-compatible lookup pointers for unstaged pairs. JLPT assignments and canonical senses stay in the review queue. |
| [Tatoeba downloads](https://tatoeba.org/en/downloads) | The pinned 5 December exports verify the exact Japanese and English text, direct links and contributor fields. The language-specific CC0 files identify the eligible CC0 sentence IDs and texts. Attributable records outside that subset use the Tatoeba text terms. Audio permissions are outside this staging audit. |
| [Robyn Speer / wordfreq](https://github.com/rspeer/wordfreq) | Bebop credits frequency to wordfreq. The website can show a frequency band on a detail page. The audited packs and list pages supply neither an exact rank nor raw frequency values. |
| [Matsushita / VDRJ](https://www.tatsumatsushita.com/english/publicationE.html) | Vocabulary Database for Reading Japanese, research reference. Bebop reports aggregate VDRJ comparisons. Reuse terms for a standalone release remain pending. |
| [NINJAL / BCCWJ1 frequency list](https://clrd.ninjal.ac.jp/bccwj/en/freq-list.html) | Publisher offers downloadable Japanese frequency lists for research and education. Independent frequency context for a later pass. Corpus scope and file-specific reuse terms matter for distribution. |
| [KFTT](http://www.phontron.com/kftt/) and [Wiktionary licensing](https://en.wiktionary.org/wiki/Wiktionary:Copyrights) | Separate language-example sources in Bebop. Their original terms and attribution travel with their text. The Phase 2 shared projection limits Bebop example text to attributable Tatoeba pairs. |
| [JLPT Read source declaration](https://jlptread.com/sources) | The examined level source points to Waller-derived Yomitan and Open Anki lists. Treat it as lineage evidence for the existing baseline family. An independently licensed fourth modern level list remains a candidate search. |
| [Official JLPT workbooks](https://www.jlpt.jp/e/samples/sampleindex.html) | Public practice workbooks select some previously used questions. Treat these document observations as official practice evidence. Individual administered sittings require a separate reliable record. The source site was in maintenance during this audit. |

## Textbook references

These commercial editions remain reference only while edition-specific dataset rights are pending. Publisher pages and library catalogue records establish the titles. The handoff uses word lists from the admitted open snapshots.

| Series | Publisher or bibliographic reference |
|---|---|
| Minna no Nihongo | [3A Network catalogue](https://www.3anet.co.jp/en/catalogue.html) |
| Mimikara Oboeru | [ALC revised N3 entry, National Diet Library](https://ndlsearch.ndl.go.jp/books/R100000002-I031313774) |
| Nihongo Soumatome | [ASK revised series](https://ask-books.com/somatome) |
| Hajimete Tango | [ASK N3 English–Vietnamese edition](https://www.ask-books.com/book-details/?slug=9784872179835) |
| Shin Kanzen Master | [3A Network N3 Vietnamese vocabulary edition](https://www.3anet.co.jp/np/books/3686/) |
| Speed Master Goi | [J Research N5 vocabulary edition, National Diet Library](https://ndlsearch.ndl.go.jp/books/R100000002-I033800064) |

## Historical research-export decision

Phase 2 identified stable word IDs, kana readings, dictionary senses, level decisions, frequency scope, official sample token counts and document IDs as missing or incomplete. It proposed seeking a separate versioned export. The owner cancelled the outreach task on 2026-12-09. Phase 3 uses independent public sources and leaves unverified occurrence counts unknown. [Phase 3 evidence decision](phase-3-n3-evidence.md)
