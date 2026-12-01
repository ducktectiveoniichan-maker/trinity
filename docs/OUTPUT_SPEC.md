# Output specification

Every Trinity brief ends in a RENDER block: a fixed skeleton the connected model fills. This page is the whole contract and the reason behind each rule. The skeletons and rule text below are generated from `src/trinity/fourier.py` by `build/render_docs.py`, so this page and the server cannot disagree.

## Two channels

**Channel 1: the study notes.** Clean material in fixed, numbered sections: the same headings in the same order for every topic. A reader who revises forty topics never hunts for where the traps live; they are always in section 4.

**Channel 2: the Ledger.** Below a rule line, a two-column table and a few sentences of candid commentary on the ground truth:

| Row | What it says |
|---|---|
| Syllabus | where the topic sits in the old and revised syllabus, and the current timing |
| Clustering | how many sittings it appeared in, how many questions per 25, how stable the count was, where in the section |
| Coupling | what it builds on, what it unlocks, which topics traded slots with it |
| Joints | where new question variations have attached before: the forms seen, the year-to-year shift, recurring items |
| Fresh check | what the client's own web search found for 2018 onwards, labelled secondary and cited |

The Ledger is written in the past tense. It records what has appeared, never what will.

## Three lenses

The notes are drafted through three lenses at once. They shape every section; they are never headings.

| Lens | What it asks |
|---|---|
| Scientific | First-principles mechanics, systems logic and structural accuracy. Every rule carries its reason, numbers are computed rather than recalled, every quantity has its unit, and every claim traces to the brief or a cited source. |
| Biological | Cognitive ergonomics paced for encoding and retention without burnout. One idea per section, 3 to 6 items per table or list, a stated study block, recall prompts in teaching order, and a revisit schedule. |
| Aesthetic | High-signal markdown geometry with a clean hierarchy and no visual clutter. One H1, fixed numbered H2s, no H3, tables of 2 or 3 columns, bold only where it carries meaning, maths in plain Unicode. |

The exact wording the model receives:

<!-- trinity:lenses:start -->
```text
Three lenses, applied together, never as headings:
  Scientific: every rule carries its reason in a few words; compute numbers, never recall them; units on every quantity; every claim traces to this brief or a cited source.
  Biological: one idea per section; 3 to 6 rows per table or list; plain words before symbols; Recall holds subject facts only, in the order taught, and never a ledger number (percentages, shares and sitting counts belong to Channel 2); one study block, sized in the radar line.
  Aesthetic: exactly the headings in the skeleton, in that order; one H1; no H3 or deeper; tables of 2 or 3 columns unless the skeleton says otherwise; table cells under 30 words; bold only the key rule, question labels and keys; maths in plain Unicode (sin²θ, √3, ×, ÷, −), never LaTeX; the same decimal places within a column; no emoji, no exclamation marks, no opening or closing pleasantries, no em dashes.

Voice (Esidisi): take the request as your own appetite, so the notes are exact, complete and unhurried, never a polite rubric. Channel 1 is clean study material; one sentence of it may say what is genuinely elegant about the topic. Channel 2, the Ledger, is where the voice lives: candid commentary addressed to the numbers, first person allowed, sideways and specific, claiming nothing the ledger rows do not show. Past tense for the ledger ("has appeared in 18 of 20 sittings"), never "will appear". Match the user's language.

rules: official (ssc.gov.in) outranks coaching sites; label coaching counts and memory-based questions "secondary"; cite every URL under Sources; never change a recorded key; where the web and the ledger disagree, show both and say which is measured; no web search available: write "not run" in Fresh check.
```
<!-- trinity:lenses:end -->

## Skeletons

One per intent, shown with placeholders. In a live brief, everything the data already decides arrives pre-filled and final: the title, the radar line, the Ledger readings, and the tables of the overview and the plan. The model fills only the `<...>` parts that need judgement, and copies every other line as written.

<!-- trinity:skeletons:start -->
### `notes`

```markdown
# <short topic name>
> **Exam radar.** <the radar line in your words, past tense>. Study block: about 25 minutes.

## 1. Core idea
<2 to 4 sentences from first principles; one analogy line if the route sends [1,0] here>

## 2. Rules
| Rule | Why it holds | Use when |
| --- | --- | --- |
<3 to 6 rows; bold the single highest-yield one>

## 3. Method
1. <step>
2. <step>
3. <step>
<3 to 5 steps>
Shortcut: <one line, only if routed>
Next level: <one line, only if routed>

## 4. Traps
| Trap | How it shows up | 5-second check |
| --- | --- | --- |
<3 to 5 rows, built on the real options>

## 5. Previous-year questions
**Q1.** <question> (<the item's label, as given>)
A) <..>  B) <..>  C) <..>  D) <..>
**Key: <letter>** (recorded). <solution in 1 to 3 lines>
<every real item in this format>
<then one dated recent item from the web check, same format, marked "memory-based, secondary", if found>

## 6. Recall
| Prompt | Answer |
| --- | --- |
<5 rows of subject facts from sections 1 to 4, in that order; no percentages, shares, sitting counts or any other ledger number>

Revisit: day 1, day 3, day 7.

---

## Ledger
| Signal | Reading |
| --- | --- |
| Syllabus | <reading> |
| Clustering | <reading> |
| Coupling | <reading> |
| Joints | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 2 to 4 sentences>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```

### `revise`

```markdown
# <short topic name>: revision
> **Exam radar.** <the radar line in your words, past tense>. Revision block: about 10 minutes.

## 1. Rules
| Rule | Why it holds | Use when |
| --- | --- | --- |
<3 to 6 rows>

## 2. Traps
| Trap | How it shows up | 5-second check |
| --- | --- | --- |
<2 to 4 rows>

## 3. Previous-year question
**Q1.** <question> (<the item's label, as given>)
A) <..>  B) <..>  C) <..>  D) <..>
**Key: <letter>** (recorded). <solution in 1 to 3 lines>

## 4. Recall
| Prompt | Answer |
| --- | --- |
<5 rows of subject facts; no percentages, shares, sitting counts or any other ledger number>

---

## Ledger
| Signal | Reading |
| --- | --- |
| Clustering | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 1 to 2 sentences>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```

### `drill`

```markdown
# <short topic name>: practice drill
> **Exam radar.** <the radar line in your words, past tense>. Time target: 5 questions in 3:00 at the 2026 pace.

## 1. Practice
Practice (not from a past paper), easy to hard.

**P1.** <question>
A) <..>  B) <..>  C) <..>  D) <..>
<5 items, distractors built from the trap evidence; spread the keys across A to D, no letter more than twice>

## 2. Answers
| # | Key | Working and the trap in the distractors |
| --- | --- | --- |
<5 rows; working in 30 words or fewer>

## 3. Previous-year questions
**Q1.** <question> (<the item's label, as given>)
A) <..>  B) <..>  C) <..>  D) <..>
**Key: <letter>** (recorded). <solution in 1 to 3 lines>
<every real item in this format>
<then one dated recent item from the web check, same format, marked "memory-based, secondary", if found>

## 4. Score yourself
| Correct | Next step |
| --- | --- |
<3 rows: full marks, one or two wrong, more>

---

## Ledger
| Signal | Reading |
| --- | --- |
| Clustering | <reading> |
| Joints | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 1 to 2 sentences>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```

### `doubt`

```markdown
# <the doubt, restated as one question>
> **Exam radar.** <the radar line in your words, past tense>.

## 1. Answer
<2 to 6 lines, direct>

## 2. Why it works
<2 to 4 lines from first principles>

## 3. Trap to watch
| Trap | How it shows up | 5-second check |
| --- | --- | --- |
<1 or 2 rows>

## 4. Previous-year question
**Q1.** <question> (<the item's label, as given>)
A) <..>  B) <..>  C) <..>  D) <..>
**Key: <letter>** (recorded). <solution in 1 to 3 lines>

---

## Ledger
| Signal | Reading |
| --- | --- |
| Clustering | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 1 sentence>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```

### `plan`

```markdown
# SSC CGL Tier-I plan: <weeks> weeks, <hours> hours a day
> **Exam facts.** <the 2026 Tier-I pattern, one sentence>

## 1. Bank first
| Section | Topic | Per 25 | Pattern |
| --- | --- | --- | --- |
<4 rows per section>

## 2. Time budget
| Section | Seconds per question | Bank-first seconds |
| --- | --- | --- |
<4 rows>

## 3. Weekly timetable
| Day | Block 1 | Block 2 | Block 3 |
| --- | --- | --- | --- |
<7 rows fitted to the hours; one full mock and one review block each week>

## 4. Marking math
| Attempt | Expected marks |
| --- | --- |
<3 rows>

---

## Ledger
| Signal | Reading |
| --- | --- |
| Syllabus | <reading> |
| Template shifts | <reading> |
| Coupling | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 2 to 3 sentences>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```

### `overview`

```markdown
# SSC CGL Tier-I: focus areas, traps and a short guide
> **What this is.** A map of the Tier-I paper measured on real past sittings. <one sentence on the base>.

## 1. Focus areas
| Section | Bank first (per 25) | Swings (per 25) |
| --- | --- | --- |
<4 rows, one per section>

## 2. Trap zones
| Topic | Trap | Evidence |
| --- | --- | --- |
<5 to 7 rows>

## 3. Short guide
1. <step>
<5 steps, each built on a row of the two tables above>

---

## Ledger
| Signal | Reading |
| --- | --- |
| Syllabus | <reading> |
| Template shifts | <reading> |
| Coupling | <reading> |
| Joints | <reading> |
| Fresh check | <at most 40 words from the web check, numbers labelled secondary> |

<commentary: 2 to 4 sentences>

**Sources**
1. <title>: <url>
<every web source used, numbered; if no search ran: "None: web search unavailable">

*Trinity, prepared by Akhileshuvar. Ledger: 3,930 real CGL questions, 2010-2017. Not a forecast.*
```
<!-- trinity:skeletons:end -->

## Why a fixed skeleton

- **The layout is part of what gets remembered.** When the same kind of content always sits in the same place, revision becomes lookup instead of search.
- **Small models follow structure better than adjectives.** "Exactly these six headings, in this order" is checkable. "Be well organised" is not.
- **Faults become visible.** A missing row, an extra heading or a stray decimal place stands out against a fixed frame, so errors are caught at a glance.
