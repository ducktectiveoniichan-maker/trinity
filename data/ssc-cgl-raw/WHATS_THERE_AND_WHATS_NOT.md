# SSC CGL LLM dataset — coverage and gaps

Compiled 1 December 2026, Asia/Calcutta (IST, UTC+5:30); aligned the same day so this note, `timeline.md` / `timeline.json`, and `exam_meta.jsonl` / `events.jsonl` agree on official-PDF figures.  
See `SCHEMA.md` (in the linked package) for field definitions and provenance rules. No question, option or answer in `questions.jsonl` / `questions_by_sitting.jsonl` was invented.

## File counts

This raw package keeps facts in separate folders, without a syllabus-linking layer.

- `questions/questions_by_sitting.jsonl`: 3,930 real questions; 3,092 with a sourced answer; 838 answers are `null` (never guessed)
- `exam_cycles/exam_meta.jsonl`: 23 cycle/origin/gap records
- `exam_cycles/events.jsonl`: 97 dated events
- `exam_cycles/timeline.json` / `timeline.md`
- `exam_cycles/pattern_history.json` / `pattern_history.md`
- `papers_index/index.csv`
- `official_text/`: extracts of official notices, annual reports (including 2024–25), result write-ups, and the 24.09.2026 vacancy PDF

Supporting on the machine (not all in this zip): official notice/result/vacancy PDFs, annual reports, 82 free sscportal PDFs under `papers/third_party/sscportal/`, crawl HTML under `llm/raw/sscportal/`, official model-paper OCR under `llm/raw/ocr/model-paper/` (too two-column/noisy to load as clean questions).

## Questions obtained, by year and tier

| Year | Tier | Questions | With sourced answer | Notes |
|------|------|-----------|---------------------|-------|
| 2010 | I | 44 | 0 | Two-column scans; thin usable text |
| 2011 | I | 428 | 0 | Answer keys mostly not recovered from two-column text |
| 2011 | II | 68 | 0 | Arithmetic Ability |
| 2012 | II | 154 | 0 | English paper; answers not reliably parsed |
| 2016 | I | 1,760 | 1,655 | Best-covered cycle |
| 2016 | II | 378 | 373 | QID-format papers |
| 2017 | I | 1,080 | 1,064 | |
| undated sample | — | 18 | 0 | Not a dated sitting |

Dated exam questions: **3,912** (of which **3,092** have a sourced answer), plus **18** undated sample-paper items.

## Unanswered questions (838 of 3,930)

All remain `null` under the no-guessing rule.

- **694** from 2010–2012, where two-column OMR layouts broke key parsing: 44 in 2010 Tier-I, 428 in 2011 Tier-I, 68 in 2011 Tier-II, 154 in 2012 Tier-II. Official 2010–2012 standalone keys are largely gone from live SSC servers.
- **126** from 2016–2017 are parser-audit candidates and were **not** filled in: 105 in 2016 Tier-I, 5 in 2016 Tier-II, 16 in 2017 Tier-I.
- **18** undated sample items.

## What is missing

| Gap | Why |
|-----|-----|
| CGL 1999–2004 | Officially the three-tier CGL years (DoPT), but no free official notices or papers were recovered. |
| CGL 2005, 2006, 2008 | Officially attested in SSC annual reports (dates, some applicant totals, results). No question papers found on the free sources used. 2007 and 2009 are **not attested** in the recovered AR lines (a gap, not proof they did not happen). |
| CGL 2010–2015 most OMR booklets | Free sscportal PDFs were downloaded (2012–2015 T1 booklets, 2014 re-exam, etc.) but they are **image scans**. `pdftotext` yielded almost no usable text. Two-column OCR of the official 2010 model paper (`CA-2010-I`) was too noisy to load as questions. HTML section pages helped only a little for 2010–11. |
| CGL 2012–2015 Tier-I questions | Same scan problem. Papers are on disk under `papers/third_party/sscportal/` for a later OCR pass. |
| CGL 2017 Tier-II; CGL 2018–2026 all tiers | Official CBT answer keys are login-gated, time-limited, and — for CGL 2026 Tier-I — subject to an explicit personal-use undertaking (para 5 of `official_text/writeups/writeup_04112026.txt`). That undertaking is a provenance constraint, not a reason to invent keys. |
| Official cut-off tables in `exam_meta.jsonl` | Applicant, appeared and selected totals from official annual reports **are** in `exam_meta.jsonl`. Category-wise cut-off *tables* are stored only when a write-up table extracted cleanly: CGL 2024 Tier-I (05.12.2024) and CGL 2025 Tier-I (18.12.2025). Other official tables remain as text under `official_text/writeups/`. |
| Scanned annual reports 2010–11 through 2014–15 | Official PDFs are image-only; applicant totals for CGL 2010–2014 (except CGL 2014 selected = 15,549 from AR 2015–16) are therefore incomplete. |

## Official applicant / selected / vacancy figures included

See `exam_cycles/exam_meta.jsonl` (and the same records in the linked package). Highlights:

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
- CGL 2024 applications **36,73,757** (Female 13,35,009, Male 23,38,730, Transgender 18) from Annual Report 2024–25 Table 1.1 (`official_pdf`). Same report, examinations-conducted table: Tier-I scheduled/appeared **35,94,257 / 18,13,060**; Tier-II **3,51,489 / 2,92,304**. Table-7.2 finally selected **18,174** (women 2,531, 13.93%; the name wraps onto the next line, but the arithmetic matches). Tier-I shortlists from the 05.12.2024 write-up: List-1 JSO **18,436**, List-2 SI Gr. II **2,833**, List-3 all other posts **1,65,240**. The write-up cites the 07.02.2019 normalisation formula.
- CGL 2025 official final write-up (14.05.2026): **15,118** provisionally shortlisted (UR 6,458, OBC 3,832, SC 2,221, EWS 1,475, ST 1,132). Notice tentative vacancies were approx. 14,582; 15,118 is the vacancy breakup used at final allocation. Official Tier-I list totals (18.12.2025): 6,196 / 2,781 / 1,30,418 (lists may overlap). FRTA expands as **First Round of Tentative Allocation**.
- CGL 2026 current tentative vacancies **10,731** as on 24.09.2026 (UR 4,412, SC 1,715, ST 804, OBC 2,772, EWS 1,028; ESM 373, OH 122, HH 138, VH 99, Other PwD 105) — `official_pdf`. The notice para 3.1 figure **approx. 12,256** is kept only as the earlier tentative.

## What was not promoted (secondary / unused)

- **Tier-I 75→60 minutes in 2017:** BankExamsToday (May 2017) and a Scribd copy of a notification say this. Official 2017 notice was not obtained. Official duration is 75 minutes in the 1 July 2016 revised scheme and 60 minutes from the official 2019 notice onward. Recorded only as `secondary_claims` in `pattern_history.json`.
- **Adda247 CGL 2025 “1,39,395 shortlisted for Tier-II”:** not in the official write-ups. (It equals the sum of the three official Tier-I list totals, which may overlap.) The **15,118** finally provisionally shortlisted figure, and its official category split, *are* official and are in the JSON.
- **Testbook** paper indexes and Hugging Face **`shravan01/exambench`** were looked at and **not used**. ExamBench is tagged Synthetic and looks like generated study notes, not a shift-keyed official CGL bank.

## Provenance reminder

Free sources only; polite rate-limiting; no candidate-login keys; no paywalled ebooks. Third-party PDFs are labelled as such in `papers_index/index.csv`. Topic dependencies in the linked package are expert-derived, not official SSC maps.
