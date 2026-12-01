# Architecture

```
            offline (build/)                                   runtime (src/trinity/)
 data/ssc-cgl-*  ──►  bernoulli_precompute.py  ──►  memory.json + items.jsonl.gz  ──►  MCP server
 data/annotations      relabel, measure, audit         (static memory)                 │
                                                                                       ├─ bernoulli.py  read the ledger
                                                                                       ├─ fermat.py     route the lattice
                                                                                       └─ fourier.py    brief + contract
```

The runtime needs only the `mcp` package. All arithmetic heavier than a dictionary lookup happens in the build, so the server starts instantly and never varies between calls.

## Bernoulli: the ledger

**Unit of observation.** One sitting's section (a section-paper): 25 questions of one subject from one shift. A section-paper counts as complete when at least 20 of its 25 items survived extraction; counts are rescaled to 25.

**Per topic**

| Field | Meaning |
|---|---|
| `slots_per_25` | Mean questions per sitting, rescaled to 25. |
| `ci90` | 90% interval from a cluster bootstrap over sittings (3,000 resamples). |
| `sittings_present`, `presence_laplace` | Raw count, and Laplace's rule of succession (k+1)/(n+2). Laplace, not a forecast: it only smooths 0 and 1. |
| `dispersion` | Variance over mean of per-sitting counts. A Poisson process gives 1. Below 0.6 the setter keeps a fixed slot; above 1.2 the count swings. |
| `band` | fixed-slot, steady, lottery, or block (swings because it arrives as a passage or data set of about 5, or not at all). |
| `position` | Mean normalised position inside the section (0 first, 1 last). |
| `by_year` | Slots per 25 in each year: template shifts between 2016 and 2017. |
| `coupling` | Spearman correlation of per-sitting counts between topics, permutation-tested, computed only within complete 2016 sittings so that a template change between years or a missing figure cannot pose as a slot swap. |
| `repeat_rate`, `recurring` | Near-duplicate stems plus options across different sittings (character 4-6 gram TF-IDF, cosine 0.85 or more, instruction boilerplate removed). |
| `option_geometry` | Median relative distance from the key to the nearest wrong option, on numeric options. Tight (10% or less) means estimation lands on a trap. |
| `archetypes` | NMF over question stems inside a topic, after stripping domain boilerplate (india, constitution, which, among and the like): word clusters, never presented as categories. |
| `joints` | Rule-based structural buckets where a topic has them (Polity: Articles & Schedules; Parliament; Executive; Amendments & Fundamental Rights/Duties; Constitutional Bodies & Judiciary). Shares appear only in the Ledger; the notes see the bucket names alone. |
| `similar` | Topics in other subsections with the closest vocabulary, for lateral cells. |
| `leverage` | Own slots plus prerequisite-graph descendants' slots, halved per hop. |
| `drift` | 2011 OMR share against 2016-17 share. Weak evidence: the 2011 scans lost figures and fused columns. |

**Per section**: entropy of the topic distribution and its exponent (effective number of topics), the paper-order skeleton, and a bank-first list (slots weighted by band reliability).

**Exam facts**: patterns, sectional timing, marking, vacancies, applicants, selections and Tier-I cut-offs exactly as the dataset stores them from official PDFs, plus the expected marks of a guess from first principles (+2 right, -0.5 wrong, 4 options: +0.125 blind, +0.333 with one option eliminated, +0.75 with two).

## Fermat: the route

Nine cells, a Moore neighbourhood in Z^2. For each request:

1. Base weights come from the intent (notes, drill, revise, doubt, plan).
2. Torque from the ledger: fixed slot +0.3 to traps and usual mistake; lottery or block +0.3 to lateral analogy, borrowed shortcut and setter's rotation; year shift +0.2 to rotation; repeat rate of 15% or more +0.3 to "why the setter asks it"; prerequisites +0.2 to cross-topic break; slot partners +0.2 to rotation; tight options +0.3 to traps; loose options +0.2 to borrowed shortcut.
3. The top `depth` cells survive (the core premise is forced for notes, revise and doubt).
4. They are ordered by a greedy shortest Manhattan path from the centre, ties to the heavier cell. The answer then moves from the familiar outwards instead of jumping around the lattice.

Every cell carries evidence from the ledger: real options for the traps, archetypes for the rotation, prerequisites for the break, similar topics for analogies.

## Fourier: the synthesis

Trinity cannot write into a model's hidden reasoning. It places text in the model's context through the channels MCP defines: server instructions (sent at connection), tool descriptions, tool results and prompts. Every brief is a tool result with numbered blocks:

| Block | Holds | Feeds |
|---|---|---|
| LEDGER | radar, syllabus, clustering, year shift, coupling, joints, option geometry | the Ledger channel and the notes' judgement |
| ROUTE | Fermat's cells, each with its evidence and the section it belongs in | Channel 1 sections |
| PAST QUESTIONS | real items with recorded keys | Previous-year questions |
| WEB CHECK | searches for the client's own web search, with rules | the Fresh check row and Sources |
| RENDER | the skeleton, pre-filled where the data decides, plus the lenses and the voice | the output, verbatim |

The overview and plan briefs carry LEDGER, WEB CHECK and RENDER only; their tables arrive pre-filled.

**Two channels.** Channel 1 is the study notes in fixed numbered sections. Channel 2 is the Ledger: Syllabus, Clustering, Coupling, Joints and Fresh check, then candid commentary in the past tense. See [`OUTPUT_SPEC.md`](OUTPUT_SPEC.md).

**Pre-filled lines.** Anything the data determines (title, radar sentence, ledger readings, overview and plan tables) is rendered by the server and copied verbatim, so it is identical across models and runs. Field tests showed small models drifting exactly where the skeleton left room: titles, raw word clusters, decimals. Pre-filling removed that room.

**Web check.** The ledger ends in 2017. Each brief names the searches that cover later years (recent exam analyses, a dated recent question, fact verification for General Awareness, the official notice) and the rules for using them: official over coaching, secondary labels, citations, recorded keys untouched, disagreements shown with both sides.

**The stance (Esidisi).** The request is the model's own appetite, so the notes are exact and complete rather than polite. Channel 2 is where the voice lives: candid, specific, addressed to the numbers. One sentence of Channel 1 may say what is genuinely elegant about the topic.

**Small models.** The weaker the model, the more the server must carry: one call returns everything, outputs are short structured lines, and `depth` scales the route to the model.
