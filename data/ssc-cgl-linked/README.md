# SSC CGL — fully linked LLM dataset

Compiled 1 December 2026, Asia/Calcutta (IST, UTC+5:30).

This zip is the **linked** package: every dated question is joined to a syllabus topic (with a confidence flag), an exam cycle, a syllabus era, related events, and a source document. It is meant to be loaded by an LLM or MCP server. It is **not** a forecast of what SSC will ask next.

The companion zip `ssc-cgl-raw.zip` keeps the same facts in separate compartments, without this joining layer.

## What’s in here

```
ssc-cgl-linked/
  README.md
  llm/
    SCHEMA.md                 field definitions + how the nine frameworks should use them
    COVERAGE.md               tagging rates, year×tier table, honest gaps
    syllabus.json
    questions.jsonl           3,930 records (3,928 tagged; 2 parse artefacts left untagged)
    topic_frequency.csv
    topic_frequency_by_year.csv
    topic_dependencies.json
    exam_meta.jsonl           cycles with stable ids (meta-cgl-YYYY, …)
    events.jsonl
    links.json                join keys and graph counts
    source_documents.jsonl    one row per question source
    graph/nodes.jsonl
    graph/edges.jsonl
    topics/<topic_id>.md      165 topic cards with sample question ids
  papers/index.csv            catalogue only (no PDFs in this zip)
  papers/text/                text extracts of the three official PDFs promoted in Phase 4
  timeline.json / timeline.md
  pattern_history.json / pattern_history.md
```

Raw official and third-party **PDFs are excluded** from this zip (they are large and already on the machine / in the research workspace). Paths in `index.csv` and `source_documents.jsonl` still name those files.

## Tagging, honestly

- **99.95%** of questions have a `topic_id` (3,928 / 3,930).
- Confidence: **high 2,144** (54.6%), **medium 713** (18.2%), **low 1,071** (27.3%).
- Low usually means a section umbrella, not a precise subtopic. Use `tag_confidence` and `n_high` / `n_medium` / `n_low` in the frequency files when you compute entropy or “never asked.”
- `black_swan_eligible` is **false** throughout: the 2016–17 sample is not every official shift, umbrellas can hide a topic, and some official English headings were unused because items were tagged more specifically.

## What is here, and what is not

**Here:** official origins (SSC 1975/1977; CGL named from 1999; 2010 revised format); pattern-change events; official applicant and selected totals for many cycles, including CGL 2024 applications **36,73,757**, CGL 2024 Tier-I shortlists **18,436 / 2,833 / 1,65,240**, CGL 2025 final **15,118**, and CGL 2026 current tentative vacancies **10,731** (earlier notice figure 12,256 retained only as history); 3,912 real questions from free public 2010–2012 and 2016–2017 papers (3,092 with sourced answers); CGL 2024 and 2025 Tier-I category cut-offs that extracted cleanly.

**Not here:** question papers for 1999–2009, most 2010–2015 scanned OMR booklets as clean text, any 2018–2026 CBT papers/keys (login-gated or paywalled; CGL 2026 keys also carry a personal-use undertaking), and official cut-off tables other than the clean 2024 and 2025 Tier-I shortlists. Details are in `llm/COVERAGE.md`.

Nothing in `questions.jsonl` was invented. If an answer was not in the source, it is `null`.
