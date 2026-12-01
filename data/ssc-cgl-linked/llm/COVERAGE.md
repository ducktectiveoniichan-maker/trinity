# SSC CGL LLM dataset — coverage and gaps

Compiled 1 December 2026, Asia/Calcutta (IST, UTC+5:30). Updated the same day so markdown and structured JSON agree on official-PDF figures.  
Fully linked package. See `SCHEMA.md` for field definitions. No question, option or answer was invented.

## Tagging (Phase 3)

| | Count | Share of 3,930 records |
|---|---:|---:|
| Tagged to a `topic_id` | 3,928 | 99.95% |
| Left untagged on purpose | 2 | 0.05% — parse artefacts (answer-key fragments), not real stems |
| **high** confidence | 2,144 | 54.6% of tagged |
| **medium** | 713 | 18.2% of tagged |
| **low** | 1,071 | 27.3% of tagged |

Methods: `keyword_section` 1,343; `section_umbrella_low` 1,023; `instruction_pattern` 999; `inherited_direction` 563.

Low-confidence tags are almost all section umbrellas (`ga.environment_society`, `gi.other`, `en.correct_english`, and a weaker quantitative fallback). They mean “this is clearly that section, but the subtopic was not safe to force.” They should not be used as precise frequency evidence.

All 3,930 questions have a `source_doc_id`. 3,912 dated exam items have `exam_meta_id` and `syllabus_era_id`. The 18 undated sample-paper items do not belong to a cycle.

## File counts

| File | Contents |
|---|---|
| `syllabus.json` | 165 stable topic IDs, 6 eras, 7 syllabus_versions |
| `questions.jsonl` | 3,930 records (3,912 dated sittings + 18 sample); 3,092 dated items have a sourced answer |
| `topic_frequency.csv` / `topic_frequency_by_year.csv` | Counts with confidence breakdown and coverage notes |
| `topic_dependencies.json` | 64 expert-derived DSM edges |
| `exam_meta.jsonl` | 23 cycle/origin/gap records, now with `id` |
| `events.jsonl` | 97 dated events (includes the 24.09.2026 vacancy revision and the 04.11.2026 personal-use undertaking) |
| `links.json` + `graph/nodes.jsonl` + `graph/edges.jsonl` | Join index and graph |
| `source_documents.jsonl` | Unique source URLs for every question |
| `topics/*.md` | 165 topic cards |

## Questions obtained, by year and tier

| Year | Tier | Questions | With sourced answer | Sittings sampled | Official/attested sittings known | Notes |
|------|------|-----------|---------------------|------------------|----------------------------------|-------|
| 2010 | I | 44 | 0 | 1 (16 May, 2nd sitting) | 2 attested | Two-column scans; thin usable text |
| 2011 | I | 428 | 0 | 4 (19 & 26 Jun, both sittings) | 4 attested | Answer keys mostly not recovered from two-column text |
| 2011 | II | 68 | 0 | 1 (4 Sep) | unknown | Arithmetic Ability |
| 2012 | II | 154 | 0 | 1–2 (16 Sep) | unknown | English paper; answers not reliably parsed |
| 2016 | I | 1,760 | 1,655 | 21 | Official window 27 Aug–11 Sep 2016 + J&K 25 Sep; **total official shift count not in the annual-report tables** | Best-covered cycle |
| 2016 | II | 378 | 373 | 6 (incl. 12 Jan 2017 re-exam) | unknown | QID-format papers |
| 2017 | I | 1,080 | 1,064 | 5 days (8–12 Aug) | Official T1 window 5–23 Aug 2017; total shifts not recorded | |

Dated exam questions: **3,912** (of which **3,092** have a sourced answer), plus **18** undated sample-paper items.

## Black-swan / never-asked

`black_swan_eligible` is **false** on every zero-count row in this build.

Reasons, all of which still apply after retagging:

- Official CBT shift totals are unknown for 2016 and 2017, so the sample is not a population.
- About a quarter of tags are low-confidence umbrellas, which can hide a specific topic.
- Several official English headings (grammar, vocabulary, writing ability, etc.) were unused because items were tagged to more specific children (synonyms, error-spotting, one-word substitution). A zero on those parent ids is a classification artefact, not evidence the skill was never tested.

Zero rows remain in the frequency files as “unobserved under this tag,” with that caveat in `coverage_note`.

## Official cut-offs parsed

Two official result write-ups produced a clean `Category / Cut-off Marks / candidates available` text table:

- CGL **2024 Tier-I** (write-up 5 December 2024, No. HQ-C11018/02/2024-C1/1): 25 category rows plus list totals List-1 JSO **18,436**, List-2 SI Gr. II **2,833**, List-3 all other posts **1,65,240**, stored on `meta-cgl-2024`. The write-up cites the 07.02.2019 normalisation formula.
- CGL **2025 Tier-I** (write-up 18 December 2025, IST): category rows for Lists 1–3 on `meta-cgl-2025`, with official list totals 6,196 / 2,781 / 1,30,418. Wrapped/ambiguous lines were not stored as marks.

Other official write-ups remain as PDFs/text under `papers/` and were not forced into numbers.

## Years and tiers with no questions (biggest gaps)

| Gap | Why |
|-----|-----|
| CGL 1999–2004 | Officially the three-tier CGL years (DoPT), but no free official notices or papers were recovered. |
| CGL 2005, 2006, 2008 | Officially attested in SSC annual reports. No question papers found on the free sources used. 2007 and 2009 are **not attested** in the recovered AR lines (a gap, not proof they did not happen). |
| Most CGL 2010–2015 OMR booklets | Free PDFs were downloaded but are **image scans**. Two-column OCR of the official 2010 model paper (`CA-2010-I`) was too noisy to load as questions. Raw OCR is not in this linked zip. |
| CGL 2012–2015 Tier-I questions | Same scan problem. PDFs exist on the machine under `papers/third_party/sscportal/` (not in this zip). |
| CGL 2017 Tier-II and all of 2018–2026 | Official CBT keys are login-gated and, for CGL 2026 Tier-I, subject to a personal-use undertaking (write-up 04.11.2026 para 5). Free sscportal 2018+ pages were ebook/paywall listings. Keys were not downloaded and must not be invented. |
| Mid-2010s applicant totals | Official annual reports 2010–11 to 2014–15 are scanned image PDFs. CGL 2014 selected (15,549) is in AR 2015–16. |
| Most official cut-off tables | CGL 2024 and 2025 Tier-I shortlist tables extracted cleanly; other official write-up tables were not forced into numbers. |

## Origins recovered (not exam papers)

- 4 Nov 1975: Subordinate Services Commission founded; renamed SSC on 26 Sep 1977. **Not** the start of CGL.
- 1988: SSC conducts the Assistants examination (DoPT).
- 21 May 1999 / effective 1 June 1999: official DoPT text dates three-tier Combined Graduate Level Examination from 1999.
- AR 2009–10 §3.6: **CGL 2010 was the first exam in the revised format and for online applications.**

## Official applicant / selected figures (see `exam_meta.jsonl`)

- CGL 2008 Preliminary: 2,44,031 applied (29.8% women).
- CGL 2015 applications 23,71,275; selected 8,511.
- CGL 2016 applications 38,03,748; T1 appeared 14,25,234; selected 10,661.
- CGL 2017 T1 29,28,826 / 15,43,962; selected 8,120.
- CGL 2018 T1 25,97,431 / 8,36,501; selected 11,103.
- CGL 2019 T1 21,77,843 / 9,79,215; selected 7,700.
- CGL 2020 T1 22,09,867 / 7,16,408; selected 7,108.
- CGL 2021 applications 21,59,723 vs T1 registered 19,63,324 (both official; do not collapse); selected 7,541.
- CGL 2022 T1 33,55,194 / 16,16,687; selected 36,001.
- CGL 2023 applications 25,27,369; T1 24,81,339 / 12,36,284; selected 7,859.
- CGL 2024 applications **36,73,757** (Female 13,35,009, Male 23,38,730, Transgender 18) from Annual Report 2024–25 Table 1.1; Tier-I scheduled/appeared 35,94,257 / 18,13,060; Tier-II 3,51,489 / 2,92,304; Table-7.2 finally selected 18,174 (women 2,531, 13.93%). Tier-I shortlists (05.12.2024 write-up): 18,436 / 2,833 / 1,65,240.
- CGL 2025 official final write-up (14.05.2026): **15,118** provisionally shortlisted (UR 6,458, OBC 3,832, SC 2,221, EWS 1,475, ST 1,132). Notice tentative vacancies were approx. 14,582; the 15,118 table is the vacancy breakup used at final allocation. Official Tier-I list totals (18.12.2025): 6,196 / 2,781 / 1,30,418 — not a unique-candidate sum.
- CGL 2026 current tentative vacancies **10,731** as on 24.09.2026 (UR 4,412, SC 1,715, ST 804, OBC 2,772, EWS 1,028; ESM 373, OH 122, HH 138, VH 99, Other PwD 105). Earlier notice para 3.1 figure: approx. **12,256**.

## Unanswered questions in `questions.jsonl`

**838 of 3,930** answers are `null` (never guessed):

- **694** from 2010–2012, where two-column OMR layouts broke key parsing: 44 in 2010 Tier-I, 428 in 2011 Tier-I, 68 in 2011 Tier-II, 154 in 2012 Tier-II.
- **126** from 2016–2017 that are parser-audit candidates (not filled in): 105 in 2016 Tier-I, 5 in 2016 Tier-II, 16 in 2017 Tier-I.
- **18** undated sample-paper items.

## What was not promoted

- The claim that Tier-I was cut from 75 to 60 minutes **in 2017** (BankExamsToday, May 2017; a Scribd copy of a notification) stays secondary. Official 2017 notice not obtained; 60 minutes is official from the 2019 notice onward.
- Adda247’s unique **1,39,395** shortlisted for CGL 2025 Tier-II is not in the official write-ups. 15,118 and the official category split above *are* official. 1,39,395 equals the sum of the three official Tier-I list totals, which may overlap.
- Hugging Face `shravan01/exambench` (tagged Synthetic) and Testbook paper indexes were looked at and **not used** as CGL ground truth.

## Provenance reminder

Free sources only; polite rate-limiting; no candidate-login keys; no paywalled ebooks. Topic dependencies are expert-derived, not official SSC maps. Frequencies are sample counts, not a forecast of the next paper.
