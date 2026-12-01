# Trinity

An MCP server that plugs SSC CGL ground truth into any LLM that speaks the Model Context Protocol.

Trinity does not write answers. The model connected to it does. Trinity hands that model three things in one call: what real past papers contained, which angles to cover and in what order, and the real past questions with their recorded keys. The model then writes the notes, the drill or the plan in the format aspirants already use.

| Engine | Codename | Named for | Job |
|---|---|---|---|
| **Bernoulli** | Wamuu (wind) | Jacob Bernoulli's law of large numbers (a topic either appears in a sitting or it does not) and Daniel Bernoulli's fluids | Measures past sittings. Static memory, precomputed offline. Never a prophet: every number is a rate over sittings that already happened. |
| **Fermat** | Kars (light) | Fermat's principle: light takes the path of least time | Routes the answer through a 3x3 lattice of angles, visiting only the cells the telemetry says matter, along the shortest path from the centre. |
| **Fourier** | Esidisi (heat) | Fourier built whole signals out of simple parts while solving the equation of heat | Synthesis. Gives the client model an output contract and a stance, so a small free model and a large one both produce a complete, exact answer. |

## What Bernoulli found

Measured from 3,930 real questions (CGL 2010-2017; 3,816 usable after cleaning, 3,081 with a recorded key). The telemetry window is CGL 2016-17 Tier-I, the most recent free papers, which already had the four-sections-of-25 shape of the current Tier-I.

- **Reasoning ran on a template.** In 2016 sittings: 3 analogies at the very start, then 3 classification, then series, nearly every sitting (dispersion 0.04 to 0.07, where 1 is pure chance).
- **English switched templates between years.** 2016 carried a comprehension passage (about 5 questions when present, none in 2017); 2017 carried a cloze passage instead, plus para jumbles, voice and narration. Inside 2016, comprehension and fill-in-the-blanks traded slots almost perfectly (rank correlation -0.99): the passage took the blanks' place.
- **Quant is about 40% advanced maths.** Algebra, geometry, trigonometry and mensuration together averaged 9.65 of 25. Algebra rose from 1.68 per 25 in 2016 to 3.45 in 2017, trigonometry from 1.68 to 2.80.
- **Science is the biggest GA block**: about 7 of 25 (biology 2.96, physics 2.29, chemistry 1.76), the same in every sitting.
- **Some options are built to catch estimation.** In profit and loss, averages and data interpretation, the nearest wrong option sits a median 5 to 8% from the key. In trigonometry and geometry it sits 25 to 37% away, so elimination usually works.

Bernoulli also audited the source labels before measuring anything. 1,666 items were relabelled and 114 junk records excluded; the details are in [`docs/AUDIT.md`](docs/AUDIT.md).

## Install

Python 3.10 or newer.

```bash
git clone https://github.com/OWNER/trinity.git
```

```bash
cd trinity && pip install .
```

That puts a `trinity` command on your PATH. Check it without any AI client:

```bash
trinity --brief "profit and loss" --intent drill
```

## Connect it to a client

Any MCP client that can launch a local (stdio) server works. Plans and menus change often, so check your client's current docs for where MCP servers are configured.

**Claude Desktop**: Settings, Developer, Edit Config, then add:

```json
{
  "mcpServers": {
    "trinity": { "command": "trinity" }
  }
}
```

If the app cannot find `trinity`, use the full path that `which trinity` (macOS/Linux) or `where trinity` (Windows) prints.

**Claude Code**:

```bash
claude mcp add trinity -- trinity
```

**Cursor, Windsurf, VS Code, LM Studio and other MCP clients**: add a server whose command is `trinity` with no arguments, in the client's MCP settings (`mcp.json` in most of them, same shape as the Claude Desktop block above).

**Remote clients** (claude.ai custom connectors, ChatGPT apps and others that take a URL): run

```bash
trinity --http --host 0.0.0.0 --port 8000
```

and put it behind a public HTTPS address. The MCP endpoint is `/mcp`. Hosting is not included here.

## What the client sees

**Tools** (all read-only)

| Tool | Use |
|---|---|
| `fourier_brief` | **Start here.** One call: telemetry, route, real past questions and the output contract. `intent` = notes, drill, revise, doubt or plan. `depth` = route cells (3 for small models, 5 to 9 for large ones). |
| `bernoulli_telemetry` | The raw numbers for a topic or a section. |
| `fermat_lattice` | The route alone, with evidence per cell. |
| `past_questions` | Real items with options and recorded keys. Never generated. |
| `exam_facts` | Official figures: pattern, sectional timing, marking, vacancies, cut-offs, dates. |

**Prompts** (slash commands in clients that support them): `notes`, `drill`, `doubt` and `plan`. Each prompt carries the whole brief inside the message, so even a model that cannot call tools gets the ground truth.

**Resources**: `trinity://coverage`, `trinity://audit`, `trinity://topics`, `trinity://topic/{id}`, `trinity://section/{gi|ga|qa|en}`.

The server's own instructions tell the model to call `fourier_brief` first. That is how Trinity steers a model: through the channels MCP provides for it (server instructions, tool descriptions, tool results and prompts). Well-behaved models treat tool output as data and follow it when it agrees with what the user asked, which is exactly the case here.

## The lattice (Fermat)

```
S = {(x, y) in Z^2 | -1 <= x <= 1, -1 <= y <= 1}

            x = -1 setter's view    x = 0 the topic       x = +1 another topic
y = +1      setter's rotation       harder version        borrowed shortcut
y =  0      why the setter asks it  core premise          lateral analogy
y = -1      setter's traps          usual mistake         cross-topic break
```

The opposing worldview in an exam is the paper setter's, so x = -1 is the setter's side. Each intent gives the nine cells base weights. Bernoulli's telemetry then applies torque: a fixed-slot topic pushes weight to traps and usual mistakes (drill the known form), a lottery or block topic pushes it to analogies, shortcuts and rotation (breadth), tight options push it to traps, recurring items push it to "why the setter asks it". The top `depth` cells are kept and visited along the shortest Manhattan path from the centre. More in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Rebuild the memory

Bernoulli's ledger is built offline from `data/` and shipped as `src/trinity/data/memory.json` and `items.jsonl.gz`.

```bash
pip install ".[build]"
```

```bash
python build/bernoulli_precompute.py
```

Hand annotations live in `data/annotations/*.jsonl`, one JSON line per question id. Correct any label there and rebuild.

## Limits, stated plainly

- No 2018-2026 question papers are in the free sources (CBT keys are login-gated). Telemetry describes 2016-17; current-pattern facts come from official notices.
- Reasoning telemetry is 2016 only (2017 sittings lost too many figure items in extraction). Quant sittings average 22 of 25 items for the same reason, so figure-heavy topics are slight undercounts.
- Labels marked `llm_annotation` were assigned by Claude while building Trinity, item by item. They are study tags, not official SSC tags.
- Nothing here forecasts a paper. "Appeared in 15 of 16 sittings" is a fact about the past.

## Tests

```bash
pip install ".[test]" && pytest -q
```

## Hosting it for claude.ai (custom connector)

claude.ai needs a running HTTPS endpoint, not a repo link. Any host that sets `$PORT` works with no flags:
`trinity` then serves stateless Streamable HTTP on `0.0.0.0:$PORT/mcp`, with a health check at `/healthz`.

- **Render (free):** New > Blueprint > this repo (`render.yaml`). Connector URL: `https://<service>.onrender.com/mcp`.
- **Any container host:** the `Dockerfile` (Hugging Face Spaces, Fly, Railway, Cloud Run).

## Claude plugin (one-file install)

`plugin/` holds a Claude plugin: the hosted connector plus a short skill on how to use it. Zip and upload it
at claude.ai > Plugins > Upload a plugin:

    cd plugin && zip -r ../trinity-plugin.zip .claude-plugin .mcp.json skills
