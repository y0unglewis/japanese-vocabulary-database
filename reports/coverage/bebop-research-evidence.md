# Bebop research evidence follow-up

Checked 9 December 2026 against the published research, support page, captured public site, official Chrome vocabulary packs and a representative query to the site's public dictionary API.

The 2026-12-09 Phase 3 owner decision cancelled the earlier plan to request missing records from Bebop or another third party. Preserve the captured research and perform independent public-source verification. Phase 3 can proceed with the pinned Chrome 0.1.39 vocabulary.

| Evidence sought | Verified availability | Phase 3 decision |
|---|---|---|
| Administered JLPT word occurrences | The research attribution concerns published sample material. A public word-level administered-test export remains unverified. | Keep counts and occurrence status unknown. |
| Official sample word occurrences | The research reports aggregate coverage using the 2009 sample booklets and 2012 practice workbook. The word-list page and pinned extension lack a per-word occurrence export. Official JLPT sample pages returned maintenance during verification. | Keep official sample counts unknown. Verify publisher scope and terms for any future import. |
| Distinct document IDs | No published mapping from a word occurrence to an individual practice collection or document was located. | Keep distinct count unknown. Require canonical IDs for document-level promotion. |
| Frequency and rank | The research uses wordfreq. A public detail page displays a frequency band. The dictionary API returned a query result `score` with no documented mapping to the research frequency or rank. | Use the separately pinned wordfreq 3.1.1 Japanese scope for provisional ranking. |
| Stable identities | All 8,654 active Chrome card IDs are distinct within the pinned release. 8,644 card rows have JMdict links. Research decision pointers and dictionary IDs are retained where present. A cross-version lexical-ID contract or research-to-card crosswalk remains unavailable. | Assign project entry and sense IDs with an immutable GUID registry. Preserve the Chrome and dictionary pointers. |

The official evidence fields remain null where unmeasured. Future observations can attach to a verified reading and sense without changing the canonical identity or Anki review schedule. [Public alternatives and decision record](phase-3-n3-evidence.md)

[Bebop research](https://bebopjapanese.com/jlpt-word-list) · [Public word detail](https://bebopjapanese.com/words/ai) · [Official JLPT samples](https://www.jlpt.jp/e/samples/sampleindex.html) · [wordfreq](https://github.com/rspeer/wordfreq)
