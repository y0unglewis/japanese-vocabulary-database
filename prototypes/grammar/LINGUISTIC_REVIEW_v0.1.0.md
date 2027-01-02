# Linguistic Review Report — Ocean & Ember Grammar v0.1.0

Date: 2027-01-02 | Scope: All 27 Minna L01–L05 pilot entries + all 6 later-level QA fixture entries + 2 provisional inventory mappings.

> **Important distinction:** This report documents an AI linguistic/pedagogical audit and remediation pass. It does **not** replace native-speaker or owner human linguistic QA before v1.0.0.

## Identity invariance
All `grammar_id`, `guid`, `minna_lesson`, `note_type_id` (`2047100001`), and deck IDs remain **100% unchanged**. Zero example sentences overlap with local `master_grammar.json`.

## Summary of remediations (22 total)

### Pilot (`data/pilot_l01_l05.json`) — 17 fixes
| ID | Lesson | Issue found | Fix applied |
|---|---|---|---|
| `oe-grm-001` | L01 | Unrealistic mistake `私わエンジニアじゃです。`; cloze prompt (`エンジニア`) mismatched production prompt (`デザイナー`) | Changed mistake to `私わエンジニアです。` → `私はエンジニアです。`; aligned cloze to `デザイナー` |
| `oe-grm-002` | L01 | Confusing mistake `私は先生じゃないでした。` | Replaced with realistic omitted-copula error `私は先生ありません。` → `私は先生じゃありません。` |
| `oe-grm-003` | L01 | Statement listed as "wrong" without question intent | Replaced with doubled-copula error `これは本ですですか。` → `これは本ですか。` |
| `oe-grm-005` | L01 | Example 2 used L08 い-adjective (`軽いです`) | Replaced with L01 sentence `リンさんも大学生です。` |
| `oe-grm-006` | L01 | Marked `にじゅうさい` as strictly wrong | Changed mistake to `一歳（いちさい）です。` → `一歳（いっさい）です。`; nuanced `はたち` as preferred/traditional |
| `oe-grm-008` | L02 | Example 2 used L14 `〜てください` | Replaced with L02 sentence `その辞書は佐藤さんのです。` |
| `oe-grm-010` | L02 | Example 2 used L10 `があります` | Replaced with L02 sentence `これは旅行の雑誌です。` |
| `oe-grm-012` | L03 | Example 2 used L10 `があります` | Replaced with L03 sentence `あそこは駅の売店です。` |
| `oe-grm-014` | L03 | ASCII parenthetical in `wrong_ja` | Cleaned to `お国はどこですか。` (moved client context to `note_en`/`note_vi`) |
| `oe-grm-015` | L03 | ASCII parenthetical in `wrong_ja` | Cleaned to `このカメラは何のカメラですか。` (moved brand/origin context to notes) |
| `oe-grm-018` | L04 | `meaning_vi` overly narrow (`Hôm nay là thứ mấy?`) | Generalized to `Thứ mấy? / Vào thứ mấy?` |
| `oe-grm-021` | L04 | ASCII parenthetical in `wrong_ja`; example 2 used L08 `あまり〜ない` | Cleaned `wrong_ja`; replaced example 2 with `夜はコーヒーを飲みません。` |
| `oe-grm-022` | L04 | Example 2 used L39 `〜ので` | Replaced with L04 sentence `昨日は残業しませんでした。` |
| `oe-grm-023` | L05 | Pattern listed 行く／来る／帰る but lacked a 来る example; used `出張します` | Simplified to `来月、大阪へ行きます。` and added `先月、日本へ来ました。` |
| `oe-grm-024` | L05 | Example 1 used L28 verb `通います` | Simplified to `毎日、自転車で大学へ行きます。` |
| `oe-grm-025` | L05 | Only 1 of 2 examples used `人 + と` (second was `一人で` exception) | Added second `人 + と` example; kept `一人で` clearly labeled as example 3 exception |
| `oe-grm-026` | L05 | Example 2 used L39 `〜ので` | Replaced with L05 sentence `休みの日はどこへも行きません。` |

### QA Fixture (`data/qa_fixture.json`) — 5 fixes
| ID | Lesson | Issue found | Fix applied |
|---|---|---|---|
| `oe-grm-072` | L15 | Unnatural subject `窓が少し暑いので` | Fixed to `部屋が少し暑いので、窓を開けてもいいですか。` |
| `oe-grm-124` | L27 | Conjugation rules only in restrictions; ASCII meta-text in `wrong_ja` | Added Group 1 / Group 2 / Irregular rows in `formations`; cleaned `wrong_ja`; added `ら抜き言葉` caution |
| `oe-grm-160` | L35 | Scope (affirmative verbs vs `〜なければ`/`〜ければ`) not stated explicitly | Added scope note referencing `oe-grm-161` and `oe-grm-162` |
| `oe-grm-171` | L37 | Example 2 (`足を踏まれました`) was possessive/adversative passive (`oe-grm-172`); missing `う→わ` rule in `formations` | Added Group 1 (`う→わ` noted) / Group 2 / Irregular rows; replaced example 2 with direct passive `会議で上司に質問されました。` |
| `oe-grm-183` | L39 | Only non-past affirmative `ので` shown | Expanded `formations` to include past/negative plain forms and polite formal `〜ますので／〜ですので` |

## Provisional inventory mappings review (no forced changes)
- **`oe-grm-165` (`〜と／〜ば／〜なら／〜たら`, L35, `provisional_meta_review`):** Retained unchanged. It overlaps `oe-grm-110`/`115`/`160`/`163`, but a synthesis comparison card can help learners distinguish all four conditionals once L35 is built. **Decision deferred to v0.3.0 (L35 authoring).**
- **`oe-grm-227` (`尊敬語と謙譲語の区別`, L50, `provisional_meta_review`):** Retained unchanged. It is a decision guide across L49–L50 rather than a standalone construction. **Decision deferred to v0.3.0 (L50 authoring).**

## Guard added
Updated `scripts/validate_grammar.py` to reject ASCII parenthetical meta-text inside `common_mistakes[*].wrong_ja`.
