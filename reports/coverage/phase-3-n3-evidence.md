# Phase 3 independent N3 evidence

The 2026-12-09 owner decision cancels third-party outreach and replaces the earlier Bebop request and Phase 3 addendum. The previously captured Bebop Chrome 0.1.39 and Phase 2 word-level provenance remain inputs. This review uses publicly accessible source documentation and a permitted pinned frequency archive. [Historical availability review](bebop-research-evidence.md)

| Source checked | Scope, access and use |
|---|---|
| Official JLPT sample questions | The site describes examples by level and test item type. On 2026-12-09 its sample and usage policy routes redirected to maintenance. No eligible N3 word-level occurrence export was verified. [Samples](https://www.jlpt.jp/e/samples/forlearners.html) · [Publisher terms](https://www.jlpt.jp/sp/e/policy.html) |
| Official JLPT practice workbooks | The Japan Foundation confirms the 2012 and 2018 volumes use selected past questions. The workbooks can identify a published sample corpus once accessible and verified. Attribution and permitted scope rely on the publisher's terms, which reserve third-party content. No session IDs or verified word occurrences were acquired. [Japan Foundation](https://www.jpf.go.jp/e/publish/japanese/index.html) · [JEES FAQ](https://info.jees-jlpt.jp/faq/test_papers.html) |
| Transparent public vocabulary lists | JLPT Read and the TRMNL vocabulary report identify Waller/Tanos lineage and approximate levels. Their documented files provide community classification or dictionary entries. They did not supply official word occurrences or document IDs. [JLPT Read sources](https://jlptread.com/sources) · [TRMNL sourcing](https://github.com/simonjgreen/trmnl-japanese-vocab/blob/main/docs/data-sourcing.md) |
| BCCWJ1 | NINJAL publishes downloadable short- and long-unit word frequency lists v1.0 for research or education. This is a balanced written corpus. Keep it reference-only for this build until the redistribution scope for the project is verified. [NINJAL word lists and terms](https://clrd.ninjal.ac.jp/bccwj/en/freq-list.html) |
| VDRJ | The Vocabulary Database for Reading Japanese is catalogued by the researcher as a reading vocabulary resource. Redistribution terms for the exact dataset were not verified. Reference only. [Matsushita Laboratory publications](https://www.tatsumatsushita.com/english/publicationE.html) |
| wordfreq 3.1.1 | The Japanese large list is downloadable and machine-readable. It combines corpus estimates for surface tokens and is admitted under CC BY-SA 4.0, with upstream credits. The exact PyPI wheel and its Japanese member are pinned. [Versioned distribution](https://pypi.org/project/wordfreq/3.1.1/) · [Terms and method](https://github.com/rspeer/wordfreq#license) |

## Official evidence

Official administered-exam and official practice/sample observations remain `null` per sense. There were zero imported observations, and P1/P2 were not assigned. No token counts, distinct document counts or year frequencies can be inferred from the Bebop aggregate study.

A verified public sample would use the normalized publisher, edition, level and document identity as the document key. Sections and mirrors can reference that key without adding documents. Store a token count and a distinct document count with the corpus scope, match method and uncertainty. Confirm that a measured zero describes the entire declared measurement scope. Keep administered sessions, official workbook/sample versions and community observations distinct. SudachiPy or MeCab can propose dictionary forms for permitted text. Reading, spelling, POS and sense require independent verification before a match can be promoted. No exam content is included in the build. [Project tier policy](../../EXAM_PRIORITY.md) · [Sudachi tokenizer](https://github.com/WorksApplications/SudachiPy)

## Provisional corpus ranking

The pinned Japanese list is `wordfreq/data/large_ja.msgpack.gz` with 214,960 measured surface tokens. The `wordfreq-exact-ja-surface-competition-rank` method v1.0.0 computes rank as one plus the number of tokens with strictly higher Zipf values in that whole list. Ties share rank. Zipf 4.00 is the chosen core threshold for v0.1.0. The licensed N3 senses with a compatible exact surface receive P3 at or above the threshold and P4 below it. Compatible variants use the highest measured rank. The pipeline keeps ambiguous entry/reading surfaces and unmeasured lexemes unranked. Senses of the same entry and reading can share a surface score. That score is scoped to the written form and carries the rank method and version, archive hash, source version and units.

| Provisional tier | Licensed senses | Prototype notes |
|---|---:|---:|
| P3 | 1,390 | 19 |
| P4 | 914 | 20 |
| Unknown | 1,315 | 11 |

The prototype places measured new notes in increasing rank order and uses the immutable GUID to break ties. Unranked notes follow measured notes. Existing Anki card IDs, due dates and FSRS state are independent of ranking. [Attribution](../../NOTICE.md) · [Phase 3 source pins](../../sources/phase3-n3.json)
