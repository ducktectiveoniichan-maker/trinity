<p align="center">
  <img src="assets/trinity.svg" width="88" alt="Trinity">
</p>

<h1 align="center">Trinity</h1>

<p align="center">
  A mini engine dedicated to fetching SSC CGL study topics in a notes-friendly format for aspirants, running on measured CGL data.<br>
  Prepared by Akhileshuvar.
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2a2d34">
  <img alt="MCP SDK 2.x" src="https://img.shields.io/badge/MCP%20SDK-2.x-c4124f">
  <img alt="Tools: read-only" src="https://img.shields.io/badge/tools-read--only-2a2d34">
</p>

Trinity is a [Model Context Protocol](https://modelcontextprotocol.io) server. Connect it to an MCP client and the model behind that client stops guessing about the SSC CGL. It receives a ledger measured from 3,930 real past questions, a route through the topic, previous-year items with their recorded keys, the searches that bring in 2018 onwards, and an exact layout to write in.

## Key features

- **Measured, not guessed.** Every number comes from real CGL sittings: how many of 25 questions a topic took, in how many sittings it appeared, how stable that count was, and where in the section it sat.
- **One layout, every time.** Output arrives in two channels: study notes in fixed, numbered sections, then a Ledger of candid commentary on the ground truth. Whatever the data decides arrives pre-filled, so it cannot drift.
- **Web-aware by design.** The ledger ends in 2017. Each brief carries the searches that bring in later papers, with rules for labelling and citing them.
- **Works with small models.** One call returns everything, and the route length scales with the model.
- **Read-only and offline.** No API keys, no network calls from the server, nothing written anywhere.

## Requirements

- Python 3.10 or newer.
- An MCP client. Web search in the client is assumed; without it the Fresh check row stays empty and the notes say so.

## Getting started

Install from GitHub:

```bash
pip install "git+https://github.com/ducktectiveoniichan-maker/trinity.git"
```

The repository is private, so pip needs your GitHub access. Installing from a clone works the same way:

```bash
git clone https://github.com/ducktectiveoniichan-maker/trinity.git && cd trinity && pip install .
```

That puts a `trinity` command on your PATH. Standard config, which most clients accept:

```json
{
  "mcpServers": {
    "trinity": { "command": "trinity" }
  }
}
```

If a client cannot find `trinity`, use the full path that `which trinity` (macOS, Linux) or `where trinity` (Windows) prints.

<details>
<summary>Claude Desktop</summary>

Settings, Developer, Edit Config. Add the standard config to `claude_desktop_config.json` and restart the app.
</details>

<details>
<summary>Claude Code</summary>

```bash
claude mcp add trinity -- trinity
```
</details>

<details>
<summary>Cursor</summary>

Add the standard config to `~/.cursor/mcp.json`, or to `.cursor/mcp.json` inside a project.
</details>

<details>
<summary>VS Code</summary>

VS Code uses a `servers` key. In `.vscode/mcp.json`:

```json
{
  "servers": {
    "trinity": { "type": "stdio", "command": "trinity" }
  }
}
```
</details>

<details>
<summary>Windsurf</summary>

Add the standard config to `~/.codeium/windsurf/mcp_config.json`.
</details>

<details>
<summary>LM Studio</summary>

Program tab, Install, Edit `mcp.json`. Add the standard config.
</details>

<details>
<summary>Codex CLI</summary>

In `~/.codex/config.toml`:

```toml
[mcp_servers.trinity]
command = "trinity"
```
</details>

<details>
<summary>Remote clients and claude.ai custom connectors (HTTP)</summary>

claude.ai needs a running HTTPS endpoint, not a repository link. Any host that sets `$PORT` works with no flags: `trinity` then serves stateless Streamable HTTP on `0.0.0.0:$PORT/mcp`, with a health check at `/healthz`.

- **Render (free):** New, Blueprint, pick this repository (`render.yaml`). Connector URL: `https://<service>.onrender.com/mcp`. The free plan sleeps after about 15 idle minutes, so the first call after a nap takes 30 to 50 seconds.
- **Any container host:** the `Dockerfile` (Hugging Face Spaces, Fly, Railway, Cloud Run).
- **Locally:** `trinity --http --port 8000`, endpoint `http://127.0.0.1:8000/mcp`.
</details>

<details>
<summary>Claude plugin (one-file install for claude.ai)</summary>

`plugin/` holds a Claude plugin: the hosted connector plus a short skill on how to use it. Zip it and upload it at claude.ai, Plugins, Upload a plugin:

```bash
cd plugin && zip -r ../trinity-plugin.zip .claude-plugin .mcp.json skills
```
</details>

## Try it

```txt
Make me SSC CGL notes on profit and loss.
Drill me on blood relations, 8 questions.
I keep getting cloze tests wrong. Why?
Give me the SSC CGL Tier-I overview: focus areas and traps.
Plan my Tier-I preparation: 10 weeks, 3 hours a day.
```

No client at hand? Print a brief in the terminal:

```bash
trinity --brief "profit and loss" --intent drill
```

```bash
trinity --overview
```

## The output

Every brief ends in a RENDER block: a fixed skeleton the model fills. Lines the data already decides (the title, the radar line, the ledger readings, the overview tables) arrive final and are copied as written. The model writes only what needs judgement.

**Channel 1, the study notes.** For `notes`: 1 Core idea, 2 Rules, 3 Method, 4 Traps, 5 Previous-year questions, 6 Recall. The same headings in the same order for every topic. The rules table changes its columns by section (facts in General Awareness, example and wrong form in English) but stays fixed within it.

**Channel 2, the Ledger.** Syllabus, Clustering, Coupling, Joints and Fresh check, then a few sentences of candid commentary in the past tense. It records what has appeared, never what will.

Three lenses shape every section without becoming headings: scientific (every rule carries its reason), biological (paced for encoding and retention, with a recall check and a revisit schedule) and aesthetic (one H1, numbered H2s, 2 or 3 column tables, Unicode maths, no clutter). The full contract, generated from the code, is in [`docs/OUTPUT_SPEC.md`](docs/OUTPUT_SPEC.md). Real outputs from a small model, with reviews, are in [`docs/fieldtest/`](docs/fieldtest/).

## Tools

<!-- trinity:tools:start -->
- **fourier_brief**
  - Title: Study brief for a topic (start here)
  - Description: Start here for any SSC CGL study request. Pass the user's own words as `query`: a topic ("profit and loss", "blood relations", "ancient history"), a topic id ("qa.trig.ratios"), or a section ("quant"). Returns one brief in five blocks: LEDGER (what past sittings measured), ROUTE (which angles to cover and where each goes), PAST QUESTIONS (real items with recorded keys), WEB CHECK (searches to run with your own web search) and RENDER (the exact output skeleton). Render it as written. intent: notes | drill | revise | doubt | plan. depth: route cells, 3 for small models, up to 9 for large.
  - Parameters:
    - `query` (string): The user's own words: a topic ("profit and loss"), a topic id ("qa.trig.ratios") or a section ("quant", "reasoning")
    - `intent` (string: notes | drill | revise | doubt | plan, optional, default `notes`): notes (full two-channel notes), drill (practice set), revise (one screen), doubt (answer one question), plan (study plan)
    - `depth` (integer, optional, default `3`): Route cells to cover, 1 to 9: 3 suits small models, 5 to 9 large ones
    - `n_practice` (integer, optional, default `5`): Questions to write when intent is drill
  - Read-only: **true**

- **exam_overview**
  - Title: Whole-exam overview (no topic needed)
  - Description: Tap the ledger directly, without naming a topic: focus areas per section, trap zones, template shifts between years, slot trades, marking math and a short study guide, as a brief with its own WEB CHECK and RENDER blocks. Optional `section`: gi (reasoning), ga (general awareness), qa (quant), en (english).
  - Parameters:
    - `section` (string: gi | ga | qa | en, optional, default `None`): Limit to one section: gi (reasoning), ga (general awareness), qa (quant), en (english)
  - Read-only: **true**

- **bernoulli_telemetry**
  - Title: Raw telemetry for a topic or section
  - Description: The numbers behind a topic or section as JSON: questions per 25 with a 90% interval, sittings present, dispersion band, position in the section, year shift, repeat rate, option geometry, question forms, coupling and prerequisites. Retrospective only. Pass a topic, a topic id, or gi | ga | qa | en.
  - Parameters:
    - `query` (string): The user's own words: a topic ("profit and loss"), a topic id ("qa.trig.ratios") or a section ("quant", "reasoning")
  - Read-only: **true**

- **fermat_lattice**
  - Title: Route through the 3x3 lattice
  - Description: Which angles to cover for one topic, in order, as JSON. Nine cells: the setter's view, the topic and other topics (x) against failure, baseline and next step (y). Telemetry torques each cell's weight; the top `depth` cells are walked along the shortest path from the centre, each with its evidence.
  - Parameters:
    - `query` (string): The user's own words: a topic ("profit and loss"), a topic id ("qa.trig.ratios") or a section ("quant", "reasoning")
    - `intent` (string: notes | drill | revise | doubt | plan, optional, default `notes`): notes (full two-channel notes), drill (practice set), revise (one screen), doubt (answer one question), plan (study plan)
    - `depth` (integer, optional, default `3`): Route cells to cover, 1 to 9: 3 suits small models, 5 to 9 large ones
  - Read-only: **true**

- **past_questions**
  - Title: Real past questions with recorded keys
  - Description: Real SSC CGL questions for a topic from the 2010-2017 papers, with options, the recorded answer key and its source. Nothing is generated. `offset` pages; `year` filters (2010, 2011, 2012, 2016, 2017). A null key means the source gave none: never fill it in silently.
  - Parameters:
    - `query` (string): The user's own words: a topic ("profit and loss"), a topic id ("qa.trig.ratios") or a section ("quant", "reasoning")
    - `n` (integer, optional, default `3`): How many items, 1 to 10
    - `year` (integer, optional, default `None`): Only this year: 2010, 2011, 2012, 2016 or 2017
    - `answered_only` (boolean, optional, default `True`): Only items with a recorded key
    - `offset` (integer, optional, default `0`): Skip this many items, to page
  - Read-only: **true**

- **exam_facts**
  - Title: Official exam facts
  - Description: Official SSC CGL facts as stored from notices, result write-ups and annual reports: pattern, sectional timing, marking, vacancies, applicants, selections, Tier-I cut-offs, normalisation, key dates and pattern changes, plus the expected marks of a guess under the negative marking.
  - Parameters:
    - `cycle` (integer, optional, default `2026`): Exam cycle year, 2008 to 2026
  - Read-only: **true**
<!-- trinity:tools:end -->

## Prompts

Each prompt carries its whole brief inside the message, so a model that cannot call tools still renders grounded output.

<!-- trinity:prompts:start -->
| Prompt | Arguments | What it does |
|---|---|---|
| `notes` | `topic` | Two-channel study notes for one SSC CGL topic, grounded in past papers. |
| `drill` | `topic`, `n` (optional) | Practice questions modelled on real past items, with answers and the traps in the distractors. |
| `doubt` | `question` | Answer a doubt, then the trap to watch and a real past question on the same idea. |
| `overview` | `section` (optional) | Focus areas, trap zones and a short guide for the whole exam or one section (gi, ga, qa, en). |
| `plan` | `weeks` (optional), `hours_per_day` (optional) | A ranked, scheduled Tier-I plan built from what past sittings contained. |
<!-- trinity:prompts:end -->

## Resources

<!-- trinity:resources:start -->
| Resource | What it holds |
|---|---|
| `trinity://coverage` | Scope, sample sizes and blind spots of the ledger. |
| `trinity://audit` | The audit of the source dataset: relabelled and excluded items, and why. |
| `trinity://topics` | Every topic id with its display name, section and whether past sittings observed it. |
| `trinity://topic/{topic_id}` | Telemetry for one topic id (see trinity://topics). |
| `trinity://section/{section}` | Paper order, bands and bank-first list for gi, ga, qa or en. |
<!-- trinity:resources:end -->

## How it works

| Engine | Codename | Named for | Job |
|---|---|---|---|
| **Bernoulli** | Wamuu (wind) | Jacob Bernoulli's law of large numbers (a topic either appears in a sitting or it does not) and Daniel Bernoulli's fluids | Measures past sittings. Static memory, built offline. |
| **Fermat** | Kars (light) | Fermat's principle: light takes the path of least time | Routes the answer through a 3x3 lattice of angles, keeping only the cells the telemetry says matter. |
| **Fourier** | Esidisi (heat) | Fourier built whole signals out of simple parts while solving the equation of heat | Synthesis: the brief, the skeleton, the lenses and the voice. |

```
            x = -1 setter's view    x = 0 the topic       x = +1 another topic
y = +1      setter's rotation       harder version        borrowed shortcut
y =  0      why the setter asks it  core premise          lateral analogy
y = -1      setter's traps          usual mistake         cross-topic break
```

The paper setter is the opposing worldview in an exam, so x = -1 is the setter's side. Telemetry shifts each cell's weight: a fixed-slot topic leans toward traps, a swinging one toward analogies and shortcuts, a facts topic away from shortcuts. The top cells are walked along the shortest path from the centre. Details: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## What the ledger found

Measured on CGL 2016-17 Tier-I (Reasoning on 2016 only), after relabelling 1,672 items, excluding 114 junk records and fixing 61 answer keys. The audit is in [`docs/AUDIT.md`](docs/AUDIT.md).

- **Reasoning ran on a template.** Three analogies, then three classification questions, opened every complete 2016 sitting (dispersion 0.04 and 0.07, where 1 is pure chance).
- **English changed templates between years.** 2016 carried a comprehension passage, 2017 a cloze passage plus para jumbles, voice and narration. Within 2016, comprehension and fill-in-the-blanks traded slots almost one for one (ρ −0.99).
- **Quant is about 40% advanced maths.** Algebra, geometry, trigonometry and mensuration averaged 9.71 of 25. Algebra rose from 1.68 to 3.45 per 25 between 2016 and 2017, trigonometry from 1.77 to 2.96.
- **Science is the largest block in General Awareness.** About 7 of 25 in every sitting (biology 2.96, physics 2.29, chemistry 1.76). Current affairs rose from 1.11 to 3.22 between the two years.
- **Some options are built to catch estimation.** In profit and loss, averages and data interpretation the nearest wrong option sat a median 6 to 8% from the key; in trigonometry and triangles, 25 to 33%.

## Configuration

| Flag | Default | Meaning |
|---|---|---|
| *(none)* | | Serve over stdio. |
| `--http` | off | Serve Streamable HTTP at `/mcp`. |
| `--host` | `127.0.0.1` | Bind address for `--http`. |
| `--port` | `8000` | Port for `--http`. |
| `--brief QUERY` | | Print the brief for `QUERY` and exit. |
| `--overview` | | Print the whole-exam overview brief and exit. |
| `--intent` | `notes` | Intent for `--brief`: notes, drill, revise, doubt, plan. |
| `--depth` | `3` | Route cells for `--brief`. |
| `--version` | | Print the version and exit. |

## Limits

> [!IMPORTANT]
> Trinity records what past papers contained. It does not forecast a paper, and "appeared in 15 of 16 sittings" is a fact about the past.

- No 2018-2026 question papers are in the free sources; CBT answer keys are login-gated. Later years come only through the client's web search, labelled secondary.
- Reasoning telemetry is 2016 only, because 2017 sittings lost too many figure items in extraction. Quant sittings average 22 of 25 surviving items for the same reason, so figure-heavy topics are slight undercounts.
- Labels marked `llm_annotation` were assigned by Claude while building Trinity, item by item. They are study tags, not official SSC tags, and live in `data/annotations/` for correction.
- Past questions keep their recorded keys. Keys that named no option were dropped to null, never guessed.

## Development

```bash
pip install -e ".[build,test]"
```

```bash
python build/bernoulli_precompute.py
```

```bash
python build/render_docs.py
```

```bash
pytest -q
```

The first rebuilds the ledger from `data/`, the second regenerates the tool reference above and the output spec from the code, the third runs the tests.

```
build/       offline precompute and doc generation
data/        the SSC CGL source dataset and hand annotations
docs/        architecture, output spec, audit, field tests
src/trinity/ the MCP server: memory, bernoulli, fermat, fourier, server
tests/       resolver, engines, output contract, MCP surface
```

## Data provenance

The questions come from free public pages and official SSC documents: notices, result write-ups and annual reports. No login-gated keys were used and nothing in the question bank was invented. The source dataset, with its own coverage notes, is in `data/`.
