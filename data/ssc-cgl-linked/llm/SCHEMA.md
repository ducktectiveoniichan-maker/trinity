# SSC CGL LLM-ready dataset schema

Compiled 1 December 2026, Asia/Calcutta (IST, UTC+5:30).  
Root: `/workspace/ssc-cgl/llm/`. This package extends the Phase 1 archive under `/workspace/ssc-cgl/`.

The dataset is built so nine systems-thinking tools can be applied without inventing exam items:

| Framework | What it consumes here | Honest limits |
|---|---|---|
| **FMEA** | `exam_meta.jsonl` (marks, time, negative marking), `topic_frequency.csv` (how often a topic is sampled), optional source-given `difficulty` on questions | Difficulty is filled only when a source states it. Occurrence counts are only over **sampled** shifts (see coverage columns). |
| **STPA** | `exam_meta.jsonl` pattern constraints; `events.jsonl` policy/control changes (who may set what, sectional timers, normalisation, scribe rules) | Control structure is inferred from official notices, not from unpublished paper-setter instructions. |
| **Bayesian updating of topic frequencies** | `topic_frequency.csv` counts by `year,tier,shift,topic_id` plus `shifts_sampled` / `shifts_known` so a posterior is not over-claimed | Treat unsampled CBT shifts as missing data, not as zeros. |
| **Markov chains of topic transitions** | `questions.jsonl` ordered by `paper_id` + `q_no` (within a paper) and by date (across shifts/years) | Transitions are only valid inside a paper or across papers that actually exist in the file. Do not interpolate missing shifts. |
| **Causal loops / stock-and-flow** | `events.jsonl` (dated shocks) and `exam_meta.jsonl` (vacancies, registered, appeared, selected) as stocks/flows | Applicant totals appear only when an official annual report or result write-up states them. |
| **Design Structure Matrix** | `topic_dependencies.json` prerequisite edges between stable `topic_id`s | Edges are marked `expert-derived` unless a source is cited. They are study dependencies, not official SSC maps. |
| **Cynefin** | `question_type` / `has_figure` / section; apply at inference time | No automatic Cynefin label is stored. A suggested mapping is documented below — do not treat it as ground truth. |
| **Black-swan (syllabus topics never asked)** | Join `syllabus.json` topics to `topic_frequency.csv`. A topic with count 0 is a **candidate** surprise only if coverage for that era is adequate | If few shifts were sampled, “never asked” is not established. Use `coverage_note` and `black_swan_eligible`. |
| **Shannon entropy of section predictability** | For each year/tier/section, the distribution of `topic_id` counts in `topic_frequency.csv` | Entropy is meaningful only when the sample of questions in that section is large and shifts_sampled is declared. |

This phase does **not** include an MCP server or a reasoning engine. It only formats the ground-truth data those tools need.

## Provenance rules (mandatory)

1. **Never invent** a question, option, or answer. If a source does not give an answer, `correct_answer` is `null`.
2. Official SSC notices, result write-ups, annual reports, and scheme/syllabus PDFs are preferred. Third-party items are allowed only from **free, public** pages (sscportal.in HTML/PDFs already listed, official model-paper OCR, archive.org, IITK SATHEE if the item is actually on the page). No paywalled or login-gated keys (including SSC candidate-login keys).
3. Every question record has `source_url` and `answer_source`. `answer_source` is one of: `official_key`, `official_model_paper`, `source_page`, `source_pdf_key`, `null`.
4. OCR text is flagged (`extraction_method: ocr`, `ocr_confidence` 0–1 or `null`). Low-confidence or garbled items may be kept only if the question text is still recognisable; otherwise they are omitted, not “cleaned up” into a new question.
5. Topic tags use a documented heuristic (`topic_assignment.method`). They are **not** official SSC tags.
6. Wikipedia’s claim that “CGL started in 1975” is **rejected**. 1975 is the founding of the Commission. Official DoPT text dates three-tier Combined Graduate Level Examination to **1999**. Official SSC annual report 2009–10 states that **CGL 2010** was the first exam in the **revised format** with **online applications**. Pre-2010 official reports describe Combined Graduate Level (Preliminary) and (Main) examinations (e.g. 2005, 2006, 2008).
7. Site terms: polite rate-limiting was used; ebook/study-kit/paywall URLs were not downloaded.

## Files

| Path | Format | Description |
|---|---|---|
| `SCHEMA.md` | Markdown | This document |
| `syllabus.json` | JSON | Hierarchical syllabus per era, stable topic IDs, `syllabus_versions` |
| `questions.jsonl` | JSONL | One real question per line |
| `topic_frequency.csv` | CSV | Counts + coverage, derived only from `questions.jsonl` |
| `topic_dependencies.json` | JSON | DSM-style edges |
| `exam_meta.jsonl` | JSONL | One record per exam cycle (and origin/pre-CGL context records) |
| `events.jsonl` | JSONL | Dated system events for causal-loop work |
| `COVERAGE.md` | Markdown | Years × tiers question counts, gaps, sources |
| `raw/` | mixed | Crawl HTML, OCR text, harvest logs (not for direct LLM load) |

Phase 1 companions (still authoritative for dates and official PDFs):

- `/workspace/ssc-cgl/timeline.json`, `timeline.md`
- `/workspace/ssc-cgl/pattern_history.json`, `pattern_history.md`
- `/workspace/ssc-cgl/papers/index.csv` and official PDFs/text under `papers/`
- `/workspace/ssc-cgl/papers/third_party/sscportal/` — free PDFs used in Phase 2
- Official annual-report text: `/workspace/ssc-cgl/papers/text/annual-reports/`

## Topic ID scheme

Stable IDs are lowercase dotted paths: `{section}.{topic}` or `{section}.{topic}.{subtopic}`.

Section codes:

| Code | Official labels (varies by era) |
|---|---|
| `gi` | General Intelligence & Reasoning; Reasoning and General Intelligence (Tier-II from 2022) |
| `ga` | General Awareness |
| `qa` | Numerical Aptitude (2010); Quantitative Aptitude / Ability / Abilities; Mathematical Abilities (Tier-II from 2022) |
| `en` | English Comprehension (Tier-I); English Language and Comprehension (Tier-II) |
| `ck` | Computer Knowledge / Proficiency (Tier-II Paper-I Section-III, from CGL 2022) |
| `st` | Statistics (Tier-II Paper for JSO / earlier Investigator & Compiler papers) |
| `fe` | General Studies — Finance and Economics (AAO Paper-III; omitted in 2024–25 cycle scheme, restored 2026) |
| `wr` | Descriptive writing (Tier-III, 2016 revised scheme through 2021) |

IDs never change across eras. `syllabus_versions` records when a topic was **added**, **removed**, **renamed** (official heading change), or **listed_explicitly** (existed in a coarser heading, later named).

## `syllabus.json`

```json
{
  "schema_version": "1.0",
  "title": "SSC CGL syllabus tree with stable topic IDs",
  "id_scheme": "section.topic[.subtopic]",
  "topics": [ { "id": "qa.percentage", "name": "Percentage", "section": "qa", "official_labels": ["Percentage", "Percentages"], "first_listed": "2010-notice" } ],
  "eras": [
    {
      "era_id": "2010-2014-omr-revised",
      "years": [2010, 2011, 2012, 2013, 2014],
      "label": "Revised three-tier OMR CGL (from 2010)",
      "sources": [],
      "tree": [
        {
          "tier": "tier-1",
          "papers": [
            {
              "paper": "tier-1",
              "sections": [
                { "section_id": "gi", "name": "General Intelligence & Reasoning", "topics": [ { "id": "gi.analogy", "children": ["gi.analogy.semantic"] } ] }
              ]
            }
          ]
        }
      ]
    }
  ],
  "syllabus_versions": [
    {
      "year": 2015,
      "notice": "CGL 2015 official notice",
      "compared_to_era": "2010-2014-omr-revised",
      "added": ["gi.analogy.semantic"],
      "removed": [],
      "renamed": [{ "from_id": "qa", "old_official_label": "Numerical Aptitude", "new_official_label": "Quantitative Aptitude" }],
      "listed_explicitly": [],
      "notes": ""
    }
  ]
}
```

Era IDs used:

- `pre-2010-prelim-main` — Officially attested Combined Graduate Level (Preliminary) and (Main) exams (at least 2005, 2006, 2008). Full topic lists for these years were **not** recovered from free official notices in this build.
- `2010-2014-omr-revised` — CGL 2010 notice (first revised-format cycle, official AR 2009–10).
- `2015-omr` — 2015 notice: detailed GI subtopics; “Quantitative Aptitude”.
- `2016-2021-cbt-descriptive` — Interviews dropped; CBT; July 2016 scheme; descriptive Tier-III; normalisation from 2019 notice.
- `2022-2025-two-tier` — Two CBT tiers; descriptive removed; Computer Knowledge module; Paper-III present 2022–23, omitted 2024–25.
- `2026-two-tier-sectional` — Paper-III restored; sectional timers; same topic headings as 2022 T2 syllabus in the 2026 notice.

## `questions.jsonl` (one object per line)

| Field | Type | Notes |
|---|---|---|
| `id` | string | Stable: `cgl-{year}-t{tier}-{paper}-{date}-{shift}-{section}-{q_no}` (unknown parts omitted) |
| `year` | int | Cycle year (CGL 2016 even if the paper was held in 2017) |
| `tier` | string | `tier-1`, `tier-2`, `tier-3`, `unknown` |
| `paper` | string or null | e.g. `tier-1`, `paper-i`, `paper-ii`, `paper-iii`, `model` |
| `date` | string or null | ISO date `YYYY-MM-DD` if known |
| `shift` | string or null | `morning`, `evening`, `afternoon`, `first-sitting`, `second-sitting`, or a source label |
| `section` | string or null | `gi`, `ga`, `qa`, `en`, `ck`, `st`, `fe`, `wr` |
| `topic_id` | string or null | Stable ID, or `null` if not assigned |
| `subtopic` | string or null | Free text from classifier or source |
| `question_text` | string | As extracted; not rewritten for style |
| `options` | object or array or null | Prefer `{ "A": "...", "B": "...", "C": "...", "D": "..." }` |
| `correct_answer` | string or null | Option key or short text; `null` if unsourced |
| `answer_source` | string or null | See provenance rules |
| `source_url` | string | Page or PDF URL |
| `local_path` | string or null | Path under `/workspace/ssc-cgl/` if stored |
| `question_type` | string or null | `mcq-4`, `mcq-5`, `figural`, `comprehension-item`, `descriptive`, `unknown` |
| `format` | string or null | Same family as `question_type` |
| `difficulty` | string or null | Only if the source states it |
| `has_figure` | boolean | True if the item refers to a figure / is image-dependent |
| `q_no` | int or null | Number in that paper/section |
| `paper_id` | string | Groups questions of one sitting |
| `qid_source` | string or null | CBT “QID : 01806” when printed on the source page |
| `extraction_method` | string | `html`, `pdf-text`, `ocr` |
| `ocr_confidence` | number or null | Present for OCR |
| `topic_assignment` | object or null | `{ "method": "heuristic_keyword", "confidence": "low|medium|high" }` |
| `notes` | string or null | Provenance caveats |

## `topic_frequency.csv`

Columns:

`topic_id,year,tier,paper,shift,date,n_questions,n_with_answer,n_has_figure,shifts_sampled,shifts_known,coverage_ratio,black_swan_eligible,coverage_note`

- One row per (`topic_id`,`year`,`tier`,`paper`,`shift` or `ALL` aggregate).
- `shifts_known` is the number of shifts/sittings **known to have been held** for that cycle and tier (from official notices/write-ups) when we have a figure; otherwise empty.
- `black_swan_eligible` is `true` only for syllabus topics in that era with `n_questions=0` **and** `coverage_ratio` (if known) of at least 0.5, or when an entire official paper type was recovered. Otherwise `false` / blank — do not claim “never asked”.

A second roll-up, `topic_frequency_by_year.csv`, aggregates over shifts.

## `topic_dependencies.json`

```json
{
  "schema_version": "1.0",
  "edge_types": ["prerequisite", "related"],
  "edges": [
    {
      "from": "qa.percentage",
      "to": "qa.profit_loss",
      "type": "prerequisite",
      "origin": "expert-derived",
      "source": null,
      "note": "Profit and loss is typically computed from percentage change."
    }
  ]
}
```

`origin` is `expert-derived` or `sourced`.

## `exam_meta.jsonl`

| Field | Type | Notes |
|---|---|---|
| `cycle` | string | e.g. `CGL 2016`, `CGL 2008`, `origin` |
| `cycle_year` | int or null | |
| `record_type` | string | `exam_cycle`, `origin`, `gap` |
| `notification` | object | date, url, local_path, file number |
| `dates` | object | application window, tier-wise held dates (prefer write-up “was conducted from…” over tentative notice windows) |
| `tiers` | array | tier names in force that cycle |
| `pattern` | object | questions, marks, duration, negative marking, sectional timing, mode (`omr`/`cbt`/`descriptive`) |
| `vacancies` | object | figure, note, source |
| `applicants` | object | `registered`, `appeared` by tier, source (official AR / write-up only) |
| `selected` | object or null | nominations where an official AR states them |
| `cut_offs` | array | `{stage, list, post_group, category, marks, candidates_available, source_url, local_path}` |
| `normalization` | object or null | rule citation |
| `notable_events` | array of event ids | pointers into `events.jsonl` |
| `sources` | array | |
| `confidence` | string | same key as Phase 1 timeline |
| `gaps` | array of strings | |

## `events.jsonl`

| Field | Type | Notes |
|---|---|---|
| `id` | string | `evt-YYYYMMDD-slug` |
| `date` | string or null | ISO; null if only a year is known |
| `date_note` | string or null | |
| `type` | string | `founding`, `policy`, `pattern_change`, `syllabus_change`, `exam_held`, `postponement`, `reexam`, `leak_or_integrity`, `court`, `normalization`, `application_process`, `other` |
| `title` | string | |
| `description` | string | |
| `cycle` | string or null | |
| `stocks_flows` | object or null | optional hints (`applicants`, `vacancies`, `selects`) |
| `source` | string | |
| `source_url` | string or null | |
| `local_path` | string or null | |
| `confidence` | string | |

## Cynefin (apply at inference; not stored as fact)

A conservative reading, for the model only:

- **Clear**: short formulaic items in a stable low-entropy topic (e.g. a standard synonym item) — still not a prediction that the next paper will look the same.
- **Complicated**: multi-step quantitative or figural items with a knowable method (`has_figure` often true).
- **Complex**: current-affairs GA; newly listed syllabus areas; first cycle after a pattern change.
- **Chaotic**: leaked/cancelled/re-exam sittings; papers whose authenticity is only memory-based.

Do not emit “this will be asked next”. Entropy and frequency are retrospective.

## Identifiers and encoding

JSON and JSONL are UTF-8. JSONL is one complete JSON object per line, no comments. Dates are ISO-8601 calendar dates. All times quoted in accompanying markdown should be labelled Asia/Calcutta (IST) when converted from official Indian dates (which already are IST) or from a timestamp with a zone.


## Phase 3 additions (fully linked package, 1 December 2026, IST)

### Extra fields on `questions.jsonl`

| Field | Type | Notes |
|---|---|---|
| `tag_confidence` | `high` / `medium` / `low` | High = a clear instruction pattern or strong keyword in the right section. Low = section-umbrella fallback when the item is clearly of that section but the subtopic is not safe to force. |
| `tag_method` | string | `instruction_pattern`, `inherited_direction` (direction line carried to the next items in the same paper), `keyword_section`, `section_umbrella_low` |
| `exam_meta_id` | string or null | Joins `exam_meta.jsonl.id` (e.g. `meta-cgl-2016`). Null for the undated sample paper. |
| `syllabus_era_id` | string or null | Joins `syllabus.json.eras[].era_id` |
| `source_doc_id` | string or null | Joins `source_documents.jsonl.doc_id` and, where the file was in the Phase 1/2 catalogue, `papers/index.csv.doc_id` |
| `related_event_ids` | array | Event ids from the parent cycle’s `notable_events` |

`topic_assignment` is retained for compatibility and repeats method/confidence.

Two records in `questions.jsonl` are deliberate parse artefacts (answer-key fragments) and are **untagged**. They are not counted as syllabus topics.

### `exam_meta.jsonl.id`

Stable ids: `meta-origin`, `meta-gap-1999-2004`, `meta-gap-2007-2009`, `meta-cgl-YYYY`.

### `topic_frequency.csv` extra columns

`n_high`, `n_medium`, `n_low` break a count down by tag confidence. `black_swan_eligible` is `true` only under a conservative rule documented in `COVERAGE.md`. In this build every zero-row is `false`, including coarse official English headings that were unused because items were tagged to more specific children (synonyms, error-spotting, etc.).

### Graph and topic cards

| Path | What |
|---|---|
| `links.json` | Join-key map and graph counts |
| `graph/nodes.jsonl` | Nodes: topic, question, exam_cycle, event, paper_document, syllabus_era, syllabus_version |
| `graph/edges.jsonl` | Edges listed in `links.json` (`question_has_topic`, `question_in_cycle`, `question_from_document`, `cycle_has_event`, `topic_in_era`, `topic_depends_on`, …) |
| `topics/<topic_id>.md` | One card per syllabus topic: year/tier counts and sample real question ids |
| `source_documents.jsonl` | One row per unique question source URL / extract |

No edge claims that a topic “will appear next”.


## Phase 4 additions (uniform official figures, 1 December 2026, IST)

Markdown (`timeline.md`, `COVERAGE.md`, `WHATS_THERE_AND_WHATS_NOT.md`, `pattern_history.md`) and structured files (`timeline.json`, `exam_meta.jsonl`, `events.jsonl`, `pattern_history.json`) were aligned on figures verified from official SSC PDFs. Coaching-site claims stay in `secondary_claims` / labelled notes and are not written as official facts.

Promoted (label `official_pdf`, with source URL and local path):

- CGL 2024 completed applications **36,73,757** (Female 13,35,009, Male 23,38,730, Transgender 18) from Annual Report 2024–25 Table 1.1. Additional clean AR 2024–25 table figures (Tier-I scheduled/appeared 35,94,257 / 18,13,060; Tier-II 3,51,489 / 2,92,304; Table-7.2 finally selected 18,174 / women 2,531 / 13.93%) are stored with table citations. Do not collapse Table 1.1 applications with the scheduled-candidates column.
- CGL 2024 Tier-I shortlists from the 05.12.2024 write-up: List-1 JSO **18,436**, List-2 SI Gr. II **2,833**, List-3 all other posts **1,65,240**, plus 25 clean category cut-off rows on `meta-cgl-2024`. The write-up cites the **07.02.2019** normalisation formula.
- CGL 2026 current tentative vacancies **10,731** as on 24.09.2026 (category and horizontal totals, plus 59 post-rows whose numeric columns sum to that total). The notice para 3.1 figure **12,256** is retained as `vacancies.earlier_tentative` only.
- CGL 2025 final write-up (14.05.2026): **15,118** provisionally shortlisted, with the official vertical category split. FRTA expands only as **First Round of Tentative Allocation**.

`exam_meta.jsonl` extra fields used in this phase: `tier1_shortlists`, `vacancies.breakdown`, `vacancies.earlier_tentative`, `vacancies.post_wise` (2026 only), `selected.breakdown` (2025). New events: `evt-20260924-cgl2026-vacancy-revision`, `evt-20261104-personal-use-undertaking`.
