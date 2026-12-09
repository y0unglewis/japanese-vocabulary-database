# Sources and admission policy
See [the source manifest](sources/manifest.json) for exact archive hashes, versions, commit IDs and row counts. Both ZIP commit IDs came from embedded archive comments and resolved against the upstream repositories. The Bebop pin covers the Chrome package, collections index, attribution notices, each level pack, and the website snapshot.

OpenJLPT and Bebop core vocabulary are admitted to staging. Open Anki JLPT contributes comparison rows. OpenJLPT and Open Anki JLPT share Waller ancestry. Bebop uses Waller, JMdict and additional classification evidence. Bebop web and extension are two representations of the same captured inventory.

JMdict, Tatoeba, Tanos and wordfreq have upstream roles in the admitted data. The 9 December JMdict file supplies recovery pointers for unstaged pairs. The 5 December Tatoeba text, CC0 and link files verify each side of imported example pairs. Commercial textbook editions, VDRJ and BCCWJ are listed with their evidence and terms in the [licensing inventory](reports/coverage/phase-2-source-inventory.md).

For each source record its URL, upstream family, version, SHA-256, acquisition date if known, license, attribution, scope, permitted use and admission status. Coverage denominators come from the pinned source rows. The [exam evidence inventory](sources/exam-evidence.json) records access and attribution separately from vocabulary admission.

## Phase 3 N3

The input is the verified Phase 1–2 Remediation ZIP, with the original Open Anki comparator archive and JMdict English XML for recovery. Bebop vocabulary comes from the previously audited Chrome 0.1.39 capture. Open Anki JLPT locators and comparison keys identify candidates. Every projected recovery form needs support from the pinned JMdict sense restrictions or an independently admitted vocabulary source. Open Anki glosses, examples and raw records remain private. Verified sample annotations can identify an existing form. Their original level remains a comparison estimate. [Phase 3 source pins](sources/phase3-n3.json)

The independently pinned wordfreq 3.1.1 Japanese large list contributes exact-surface Zipf scores and ranks under CC BY-SA 4.0. The project source and scope remain visible on each frequency record. The owner cancelled third-party outreach on 2026-12-09. Public official exam and practice metadata can be considered when reuse and matching are verified. [Public evidence and licensing](reports/coverage/phase-3-n3-evidence.md)
