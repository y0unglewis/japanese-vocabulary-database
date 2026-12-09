# Sources and admission policy
See [the source manifest](sources/manifest.json) for exact archive hashes, versions, commit IDs and row counts. Both ZIP commit IDs came from embedded archive comments and resolved against the upstream repositories. The Bebop pin covers the Chrome package, collections index, attribution notices, each level pack, and the website snapshot.

OpenJLPT and Bebop core vocabulary are admitted to staging. Open Anki JLPT contributes comparison rows. OpenJLPT and Open Anki JLPT share Waller ancestry. Bebop uses Waller, JMdict and additional classification evidence. Bebop web and extension are two representations of the same captured inventory.

JMdict, Tatoeba, Tanos and wordfreq have upstream roles in the admitted data. The 9 December JMdict file supplies recovery pointers for unstaged pairs. The 5 December Tatoeba text, CC0 and link files verify each side of imported example pairs. Commercial textbook editions, VDRJ and BCCWJ are listed with their evidence and terms in the [licensing inventory](reports/coverage/phase-2-source-inventory.md).

For each source record its URL, upstream family, version, SHA-256, acquisition date if known, license, attribution, scope, permitted use and admission status. Coverage denominators come from the pinned source rows. The [exam evidence inventory](sources/exam-evidence.json) records access and attribution separately from vocabulary admission.
