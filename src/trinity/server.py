"""Trinity MCP server.

A mini engine dedicated to fetching SSC CGL study topics in a notes-friendly format for aspirants, running on
measured CGL data. Prepared by Akhileshuvar.

    trinity                                   stdio (Claude Desktop, Claude Code, Cursor, VS Code, LM Studio, ...)
    trinity --http --port 8000                Streamable HTTP at http://127.0.0.1:8000/mcp
    trinity --brief "profit and loss"         print a brief without any client
    trinity --overview                        print the whole-exam overview brief
"""
from __future__ import annotations

import argparse
import base64
import json
import os
from importlib import resources
from typing import Annotated, Literal

from mcp.server import MCPServer
from pydantic import Field
from mcp.types import Icon, ToolAnnotations

from . import __version__
from . import bernoulli as B
from . import fermat as F
from . import fourier as FO
from . import memory as M

Intent = Literal["notes", "drill", "revise", "doubt", "plan"]
Section = Literal["gi", "ga", "qa", "en"]
Query = Annotated[str, Field(description="The user's own words: a topic (\"profit and loss\"), a topic id "
                                         "(\"qa.trig.ratios\") or a section (\"quant\", \"reasoning\")")]
IntentArg = Annotated[Intent, Field(description="notes (full two-channel notes), drill (practice set), revise (one "
                                                "screen), doubt (answer one question), plan (study plan)")]
Depth = Annotated[int, Field(description="Route cells to cover, 1 to 9: 3 suits small models, 5 to 9 large ones")]
RO = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)


def _icon() -> list[Icon]:
    svg = resources.files("trinity.data").joinpath("trinity.svg").read_bytes()
    return [Icon(src="data:image/svg+xml;base64," + base64.b64encode(svg).decode(), mime_type="image/svg+xml",
                 sizes=["any"])]


mcp = MCPServer(
    "trinity",
    title="Trinity",
    description=FO.IDENTITY.split(": ", 1)[1],
    instructions=FO.INSTRUCTIONS,
    version=__version__,
    icons=_icon(),
)


def _topic_or_error(query: str) -> tuple[str | None, dict]:
    r = M.resolve(query)
    return (r.id, r.as_dict()) if r.kind == "topic" else (None, r.as_dict())


@mcp.tool(title="Study brief for a topic (start here)", annotations=RO)
def fourier_brief(query: Query, intent: IntentArg = "notes", depth: Depth = 3,
                  n_practice: Annotated[int, Field(description="Questions to write when intent is drill")] = 5) -> str:
    """Start here for any SSC CGL study request. Pass the user's own words as `query`: a topic ("profit and
    loss", "blood relations", "ancient history"), a topic id ("qa.trig.ratios"), or a section ("quant").
    Returns one brief in five blocks: LEDGER (what past sittings measured), ROUTE (which angles to cover and
    where each goes), PAST QUESTIONS (real items with recorded keys), WEB CHECK (searches to run with your
    own web search) and RENDER (the exact output skeleton). Render it as written.
    intent: notes | drill | revise | doubt | plan. depth: route cells, 3 for small models, up to 9 for large."""
    return FO.brief(query, intent, depth, n_practice)


@mcp.tool(title="Whole-exam overview (no topic needed)", annotations=RO)
def exam_overview(section: Annotated[Section | None, Field(description="Limit to one section: gi (reasoning), ga "
                                                                     "(general awareness), qa (quant), en (english)")]
                  = None) -> str:
    """Tap the ledger directly, without naming a topic: focus areas per section, trap zones, template shifts
    between years, slot trades, marking math and a short study guide, as a brief with its own WEB CHECK and
    RENDER blocks. Optional `section`: gi (reasoning), ga (general awareness), qa (quant), en (english)."""
    return FO.overview_brief(section)


@mcp.tool(title="Raw telemetry for a topic or section", annotations=RO)
def bernoulli_telemetry(query: Query) -> dict:
    """The numbers behind a topic or section as JSON: questions per 25 with a 90% interval, sittings present,
    dispersion band, position in the section, year shift, repeat rate, option geometry, question forms,
    coupling and prerequisites. Retrospective only. Pass a topic, a topic id, or gi | ga | qa | en."""
    r = M.resolve(query)
    if r.kind == "section":
        return B.section_map(r.id)
    if r.kind != "topic":
        return {"resolution": r.as_dict(), "hint": "pass a topic, a topic id or a section"}
    return {"resolution": r.as_dict(), **B.telemetry(r.id)}


@mcp.tool(title="Route through the 3x3 lattice", annotations=RO)
def fermat_lattice(query: Query, intent: IntentArg = "notes", depth: Depth = 3) -> dict:
    """Which angles to cover for one topic, in order, as JSON. Nine cells: the setter's view, the topic and
    other topics (x) against failure, baseline and next step (y). Telemetry torques each cell's weight; the
    top `depth` cells are walked along the shortest path from the centre, each with its evidence."""
    tid, res = _topic_or_error(query)
    if tid is None:
        return {"resolution": res, "hint": "the lattice works on one topic"}
    return {"resolution": res, **F.lattice(tid, intent, depth)}


@mcp.tool(title="Real past questions with recorded keys", annotations=RO)
def past_questions(query: Query,
                   n: Annotated[int, Field(description="How many items, 1 to 10")] = 3,
                   year: Annotated[int | None, Field(description="Only this year: 2010, 2011, 2012, 2016 or 2017")] = None,
                   answered_only: Annotated[bool, Field(description="Only items with a recorded key")] = True,
                   offset: Annotated[int, Field(description="Skip this many items, to page")] = 0) -> dict:
    """Real SSC CGL questions for a topic from the 2010-2017 papers, with options, the recorded answer key and
    its source. Nothing is generated. `offset` pages; `year` filters (2010, 2011, 2012, 2016, 2017). A null key
    means the source gave none: never fill it in silently."""
    tid, res = _topic_or_error(query)
    if tid is None:
        return {"resolution": res, "items": []}
    n = max(1, min(10, int(n)))
    its = F.pick_items(tid, n, skip=max(0, int(offset)), year=year, answered_only=answered_only)
    return {"resolution": res, "topic": tid, "count": len(its), "items": [F.item_view(i) for i in its],
            "note": "Real items. Figure-dependent items are skipped because figures are not stored."}


@mcp.tool(title="Official exam facts", annotations=RO)
def exam_facts(cycle: Annotated[int, Field(description="Exam cycle year, 2008 to 2026")] = 2026) -> dict:
    """Official SSC CGL facts as stored from notices, result write-ups and annual reports: pattern, sectional
    timing, marking, vacancies, applicants, selections, Tier-I cut-offs, normalisation, key dates and pattern
    changes, plus the expected marks of a guess under the negative marking."""
    mem = M.memory()
    c = mem["exam"]["cycles"].get(str(cycle))
    known = sorted(k for k in mem["exam"]["cycles"] if k.isdigit())
    if c is None:
        return {"error": f"no record for cycle {cycle}", "cycles_known": known}
    by_list: dict = {}
    for x in c.get("cut_offs") or []:
        by_list.setdefault(x.get("list") or "?", []).append({"category": x.get("category"), "marks": x.get("marks")})
    events = [e for e in mem["exam"]["key_events"] if str(cycle) in str(e.get("cycle") or "")
              or (e.get("date") or "").startswith(str(cycle))][:10]
    return {"cycle": c.get("cycle"), "pattern": c.get("pattern"), "vacancies": c.get("vacancies"),
            "applicants": c.get("applicants"), "selected": c.get("selected"),
            "tier1_cutoffs_by_list": by_list or None, "normalisation": c.get("normalization"),
            "timeline": c.get("timeline"), "events": events, "gaps": c.get("gaps"),
            "guess_expected_value": mem["exam"]["guess_ev"],
            "seconds_per_question_2026": B.seconds_per_question(), "cycles_known": known}


# ------------------------------------------------------------------ resources
def _data_text(name: str) -> str:
    return resources.files("trinity.data").joinpath(name).read_text(encoding="utf-8")


@mcp.resource("trinity://coverage", title="Coverage and blind spots", mime_type="text/markdown")
def coverage() -> str:
    """Scope, sample sizes and blind spots of the ledger."""
    mem = M.memory()
    lines = ["# Trinity coverage", "", FO.IDENTITY, "", mem["scope"], "", mem["caveat"], "",
             "| Section | Base | Effective topics |", "|---|---|---:|"]
    for v in mem["sections"].values():
        lines.append(f"| {v['name']} | {v['base']} | {v['effective_topics']} |")
    cnt = mem["counts"]
    lines += ["", f"Items: {cnt['items']:,} (usable {cnt['live']:,}, with recorded keys {cnt['answered']:,})."]
    return "\n".join(lines)


@mcp.resource("trinity://audit", title="How the source labels were corrected", mime_type="text/markdown")
def audit() -> str:
    """The audit of the source dataset: relabelled and excluded items, and why."""
    return _data_text("AUDIT.md")


@mcp.resource("trinity://topics", title="Topic ids", mime_type="application/json")
def topics() -> str:
    """Every topic id with its display name, section and whether past sittings observed it."""
    rows = [{"id": k, "name": v.get("short") or v["name"], "official": v["name"], "section": v["section"],
             "observed": bool(v.get("telemetry"))} for k, v in sorted(M.memory()["topics"].items())]
    return json.dumps(rows, ensure_ascii=False)


@mcp.resource("trinity://topic/{topic_id}", title="One topic's telemetry", mime_type="application/json")
def topic_resource(topic_id: str) -> str:
    """Telemetry for one topic id (see trinity://topics)."""
    return json.dumps(B.telemetry(topic_id), ensure_ascii=False)


@mcp.resource("trinity://section/{section}", title="One section's paper order", mime_type="application/json")
def section_resource(section: str) -> str:
    """Paper order, bands and bank-first list for gi, ga, qa or en."""
    return json.dumps(B.section_map(section), ensure_ascii=False)


# ------------------------------------------------------------------ prompts
# Each prompt carries its whole brief, so a model that cannot call tools still renders grounded output.
@mcp.prompt(title="Study notes for a topic")
def notes(topic: str) -> str:
    """Two-channel study notes for one SSC CGL topic, grounded in past papers."""
    return f"Write SSC CGL study notes on: {topic}\n\n" + FO.brief(topic, "notes", 4)


@mcp.prompt(title="Practice drill for a topic")
def drill(topic: str, n: str = "5") -> str:
    """Practice questions modelled on real past items, with answers and the traps in the distractors."""
    k = int(n) if str(n).isdigit() else 5
    return f"Make a practice drill of {k} questions on: {topic}\n\n" + FO.brief(topic, "drill", 4, k)


@mcp.prompt(title="Clear a doubt")
def doubt(question: str) -> str:
    """Answer a doubt, then the trap to watch and a real past question on the same idea."""
    return f"My doubt: {question}\n\n" + FO.brief(question, "doubt", 3)


@mcp.prompt(title="Whole-exam overview")
def overview(section: str = "") -> str:
    """Focus areas, trap zones and a short guide for the whole exam or one section (gi, ga, qa, en)."""
    sec = section if section in M.SECTIONS else None
    return "Give me the SSC CGL Tier-I overview.\n\n" + FO.overview_brief(sec)


@mcp.prompt(title="Study plan")
def plan(weeks: str = "8", hours_per_day: str = "4") -> str:
    """A ranked, scheduled Tier-I plan built from what past sittings contained."""
    return (f"Build my SSC CGL Tier-I plan: {weeks} weeks, {hours_per_day} hours a day.\n\n"
            + FO.plan_brief(weeks, hours_per_day))


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_request):
    """Liveness probe for hosts (Render, Fly, Spaces). Touches the ledger so a broken data file fails it."""
    from starlette.responses import JSONResponse
    return JSONResponse({"ok": True, "version": __version__, "topics": len(M.memory()["topics"])})


def main() -> None:
    # A host that sets $PORT (Render, Railway, Fly, Cloud Run, Spaces) gets HTTP on 0.0.0.0 with no flags.
    env_port = os.environ.get("PORT")
    ap = argparse.ArgumentParser(prog="trinity", description=FO.IDENTITY)
    ap.add_argument("--http", action="store_true", default=bool(env_port),
                    help="serve Streamable HTTP instead of stdio (implied when $PORT is set)")
    ap.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0" if env_port else "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(env_port or 8000))
    ap.add_argument("--brief", metavar="QUERY", help="print the brief for QUERY and exit")
    ap.add_argument("--overview", action="store_true", help="print the whole-exam overview brief and exit")
    ap.add_argument("--intent", default="notes", choices=FO.INTENTS)
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--version", action="version", version=f"trinity {__version__}")
    a = ap.parse_args()
    if a.overview:
        print(FO.overview_brief())
        return
    if a.brief is not None:
        print(FO.brief(a.brief, a.intent, a.depth))
        return
    if a.http:
        # Stateless + JSON: every request stands alone, so restarts, cold starts and multiple
        # instances never strand a client on a dead session id. Trinity keeps no per-client state.
        mcp.run(transport="streamable-http", host=a.host, port=a.port, stateless_http=True, json_response=True)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
