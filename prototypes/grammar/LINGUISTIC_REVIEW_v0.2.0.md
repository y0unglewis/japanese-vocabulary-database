# Linguistic Review Report — Ocean & Ember JLPT N5 Grammar v0.2.0

Date: 2027-01-02 | Scope: All 118 canonical N5 grammar entries across Minna no Nihongo Lessons 01–25 (27 accepted v0.1.0 pilot entries preserved + 91 newly authored entries across 4 batches), plus promotion of `oe-grm-072` (L15) and `oe-grm-091` (L19) from `qa_fixture.json`.

> **Important distinction:** This report records an automated + AI linguistic/pedagogical review pass. It does **not** constitute native-speaker or owner human linguistic QA. Human/native review and real-device Anki Desktop/AnkiDroid acceptance remain pending before v1.0.0.

## Identity & overlap checks
- All 118 N5 `grammar_id`, `guid`, `minna_lesson`, `note_type_id` (`2047100001`), and lesson deck IDs (`2047201001`–`2047201025`) match `data/inventory.json` exactly.
- Zero duplicate IDs, GUIDs, note IDs, or card IDs across all 5 N5 batch files and remaining 4-entry N4 `qa_fixture.json`.
- TSV export quotes leading-`#` GUIDs (preserving `oe-grm-079`, GUID `#0({vX[igj`, from being skipped as a comment line by Anki 26.11's TSV importer).
- Zero example sentence overlaps with local `master_grammar.json` (verified programmatically on every batch).
- Zero ASCII parenthetical meta-text inside `common_mistakes[*].wrong_ja` (enforced by `validate_grammar.py`).

## Batch QA fixes caught and applied during authoring
- **Batch 1 (L06–L10, 27 notes):**
  - `oe-grm-035`: simplified example 1 to avoid L14 て-form (`クッキーをあげました`).
  - `oe-grm-037`: replaced dialogue-fragment `wrong_ja` with clean `いいえ、まだ食べません。` → `いいえ、まだです。`.
  - `oe-grm-040`: removed drafting note from example 1 tuple (`新しいかばんを買いました。`).
  - `oe-grm-054`: cleaned `wrong_ja` to pure `机とやいすがあります。`.
- **Batch 2 (L11–L15, 21 notes + promoted `oe-grm-072`):**
  - `oe-grm-064` & `oe-grm-066`: cleaned mixed meta-text out of `wrong_ja`; removed L39 `〜ので` from `oe-grm-066` example 2.
  - Promoted `oe-grm-072` (`〜てもいいですか`) verbatim with preserved GUID `2Bb[Te+$Vk` into canonical Lesson 15 deck.
- **Batch 3 (L16–L20, 22 notes + promoted `oe-grm-091`):**
  - `oe-grm-083`: automatic overlap guard caught `靴を脱がなくてもいいです。` matching `master_grammar.json`; replaced with original `今日は料理を作らなくてもいいです。`.
  - `oe-grm-080`: replaced L39 `〜ので` with L09 `〜から`.
  - `oe-grm-093`: cleaned drafting text in `restrictions_en`.
  - `oe-grm-097`: clarified neutral casual omission of `だ` (vs rough/emphatic `だ？`); replaced `wrong_ja` with genuine ungrammatical `明日は暇な？`.
  - Promoted `oe-grm-091` (`〜たことがある`) verbatim with preserved GUID `JPM9?1::ik` into canonical Lesson 19 deck.
- **Batch 4 (L21–L25, 21 notes):**
  - `oe-grm-108`: replaced aspect-dependent `wrong_ja` (and ASCII note) with genuine grammatical error `国へ帰りますとき、おみやげを買いました。`.
  - `oe-grm-114`: removed L39 `〜ので` from example 1.
  - `oe-grm-117`: replaced L35 `〜ば` example 2 with N5-level `日曜日でも、この店は開いています。`; fixed typo `雨てもの` → `雨ても`.

## Suspected N5 coverage gaps noted separately (inventory NOT altered)
The canonical 227-entry baseline was kept strictly unchanged (no silent additions, merges, or renumbering). Minor foundational items worth evaluating in a future audit:
1. **`N が` (new info / subject focus)** as a dedicated standalone card before L09/L10 (currently introduced inside contrast notes of `oe-grm-001`, `045`, `050`, `051`).
2. **Basic question words summary** (`だれ／どなた`, `何`, `いつ`, `どこ`) — currently distributed across lesson entries.
3. **Polite sentence-ending particles `ね` and `よ`** — currently illustrated in examples without standalone cards.
4. **Additional common N5 counters** (`〜本`, `〜杯`, `〜冊`, `〜匹`, `〜つ` beyond `ひとつ〜とお`) — currently grouped/sampled in L11.
5. **Adverbial negation pairs** (`何も〜ません`, `だれも〜ません`, `全然〜ません`) — currently referenced inside `oe-grm-026` and `oe-grm-047`.

## Provisional inventory items
`oe-grm-165` (L35) and `oe-grm-227` (L50) remain `provisional_meta_review` (deferred to v0.3.0).

## Final editorial acceptance remediation (post-`2e7b715`)
Scanned all 118 N5 `common_mistakes` pairs and restrictions to separate grammatically valid / context-dependent or colloquial forms from genuine grammatical errors, and to fix unnatural corrected examples. Applied 12 surgical fixes with 100% `grammar_id`, `guid`, `minna_lesson`, note type (`2047100001`), and deck ID invariance, and zero example overlap with `master_grammar.json`:
- **`oe-grm-031` (L06):** replaced garbled `いっしょに昼ごはんを食べませんかはい。` with genuine error `食べませんですか` → `食べませんか`.
- **`oe-grm-037` (L07):** explicitly distinguished grammatically valid `いいえ、まだ食べません` (contextually unsuitable for "not yet") in `restrictions_en`/`restrictions_vi`; replaced `common_mistakes[0]` with genuine error `いいえ、まだじゃありません。` → `いいえ、まだです。`.
- **`oe-grm-042` (L08):** replaced colloquial `日本の生活はどんなですか。` with genuine error `日本の生活はどうなですか。` → `日本の生活はどうですか。`.
- **`oe-grm-043` (L08):** softened colloquial rule to standard Japanese in `restrictions_en`/`restrictions_vi`; replaced `common_mistakes[0]` with genuine error `東京はどんなな町ですか。` → `東京はどんな町ですか。`.
- **`oe-grm-062` (L12):** replaced valid fronted `バスより電車は速いです。` with genuine error `電車はバスにより速いです。` → `電車はバスより速いです。`.
- **`oe-grm-063` (L12):** noted bare `お茶が好きです` as grammatical in `contrast_notes_en`/`contrast_notes_vi`; replaced `common_mistakes[0]` with genuine error `お茶ほうが好きです。` → `お茶のほうが好きです。`.
- **`oe-grm-077` (L16):** moved valid `V₁たから` ("because") vs `V₁てから` ("after") distinction into `contrast_notes_en`/`contrast_notes_vi`; replaced `common_mistakes[0]` with genuine error `手を洗うてから、食べます。` → `手を洗ってから、食べます。`.
- **`oe-grm-078` (L16):** replaced contrastively interpretable `この町が食べ物はおいしいです。` with genuine particle error `この町は食べ物でおいしいです。` → `この町は食べ物がおいしいです。`.
- **`oe-grm-083` (L17):** replaced valid colloquial `明日は来ないでもいいです。` with genuine error `明日は来ないくてもいいです。` → `明日は来なくてもいいです。`.
- **`oe-grm-093` (L19):** replaced kanji-ambiguous `日本語が上手くなりました。` (readable as valid `うまくなりました`) with unambiguous な-adjective error `部屋が静かくなりました。` → `部屋が静かになりました。`.
- **`oe-grm-104` (L22):** fixed mismatched `wrong_ja` so `は` marks the clause subject `私` (`私は昨日買った本はおもしろいです。` → `私が昨日買った本はおもしろいです。`).
- **`oe-grm-117` (L25):** fixed unnatural particle `明日が雨でも` → natural `明日は雨でも、出かけます。` (wrong: `明日は雨ても、出かけます。`).
