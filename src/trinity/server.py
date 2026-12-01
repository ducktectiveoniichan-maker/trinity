"""Trinity MCP server: Bernoulli measures, Fermat routes, Fourier synthesises.

    trinity                      stdio (Claude Desktop, Claude Code, Cursor, LM Studio, ...)
    trinity --http --port 8000   Streamable HTTP at http://127.0.0.1:8000/mcp
    trinity --brief "profit and loss" --intent drill     print a brief, no client needed
"""
from __future__ import annotations

import argparse
import json
import os
from importlib import resources
from typing import Literal

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from . import __version__
from . import bernoulli as B
from . import fermat as F
from . import fourier as FO
from . import memory as M

Intent = Literal["notes", "drill", "revise", "doubt", "plan"]
RO = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)

mcp = MCPServer(
    "trinity",
    title="Trinity",
    description="SSC CGL ground truth for any LLM: Bernoulli measures, Fermat routes, Fourier synthesises.",
    instructions=FO.INSTRUCTIONS,
    version=__version__,
)


def _topic_or_error(query: str) -> tuple[str | None, dict]:
    r = M.resolve(query)
    if r.kind == "topic":
        return r.id, r.as_dict()
    return None, r.as_dict()


@mcp.tool(title="Fourier: start here (one-call study brief)", annotations=RO)
def fourier_brief(query: str, intent: Intent = "notes", depth: int = 3, n_practice: int = 5) -> str:
    """START HERE for any SSC CGL study request. Pass the user's own words as `query` (a topic like
    "profit and loss", "blood relations", "ancient history", a section like "quant", or "exam pattern").
    Returns, in one call: Bernoulli's telemetry from real past sittings, Fermat's route (which angles to
    cover, in order, with evidence), real past questions with recorded answer keys, and an output
    contract for the answer. intent: notes | drill | revise | doubt | plan. depth: how many route cells
    (3 for small models, 5 to 9 for large ones). n_practice: questions to write when intent is drill."""
    return FO.brief(query, intent, depth, n_practice)


@mcp.tool(title="Bernoulli: topic or section telemetry", annotations=RO)
def bernoulli_telemetry(query: str) -> dict:
    """Raw numbers behind a topic or a section: questions per 25 in past sittings with a 90% interval,
    how many sittings it appeared in, whether it is a fixed slot or swings (dispersion), where it sits in
    the section, year-to-year shift, repeat rate, option geometry, archetypes, coupling, prerequisites.
    Retrospective only; never a forecast. Pass a topic, a topic id, or a section (gi, ga, qa, en)."""
    r = M.resolve(query)
    if r.kind == "section":
        return B.section_map(r.id)
    if r.kind != "topic":
        return {"resolution": r.as_dict(), "hint": "pass a topic or a section"}
    return {"resolution": r.as_dict(), **B.telemetry(r.id)}


@mcp.tool(title="Fermat: route through the 3x3 lattice", annotations=RO)
def fermat_lattice(query: str, intent: Intent = "notes", depth: int = 3) -> dict:
    """Which angles to cover for a topic and in what order. Nine cells: the setter's view, the topic
    itself and other topics (x) against failure, baseline and next step (y). Telemetry torques each
    cell's weight; the top `depth` cells are visited along the shortest path from the centre, each
    with evidence (real options, archetypes, partners, prerequisites)."""
    tid, res = _topic_or_error(query)
    if tid is None:
        return {"resolution": res, "hint": "the lattice works on one topic; pass a topic"}
    return {"resolution": res, **F.lattice(tid, intent, depth)}


@mcp.tool(title="Past questions (real, with recorded keys)", annotations=RO)
def past_questions(query: str, n: int = 3, year: int | None = None, answered_only: bool = True,
                   offset: int = 0) -> dict:
    """Real SSC CGL questions for a topic from the 2010-2017 papers, with options, the recorded answer
    key and its source. Nothing here is generated. Use offset to page; year to filter (2010, 2011, 2012,
    2016, 2017). Keys are null when the source did not give one; never fill them in silently."""
    tid, res = _topic_or_error(query)
    if tid is None:
        return {"resolution": res, "items": []}
    n = max(1, min(10, int(n)))
    its = F.pick_items(tid, n, skip=max(0, int(offset)), year=year, answered_only=answered_only)
    return {"resolution": res, "topic": tid, "count": len(its), "items": [F.item_view(i) for i in its],
            "note": "Real items. Figure-dependent items are skipped because the figure is not stored."}


@mcp.tool(title="Exam facts (official figures)", annotations=RO)
def exam_facts(cycle: int = 2026) -> dict:
    """Official SSC CGL facts as stored from notices, result write-ups and annual reports: pattern,
    sectional timing, marking, vacancies, applicants, selections, Tier-I cut-offs, normalisation, key
    dates and pattern changes. Also the expected marks of a guess under the negative marking."""
    mem = M.memory()
    c = mem["exam"]["cycles"].get(str(cycle))
    known = sorted(k for k in mem["exam"]["cycles"] if k.isdigit())
    if c is None:
        return {"error": f"no record for cycle {cycle}", "cycles_known": known}
    cuts = c.get("cut_offs") or []
    by_list: dict = {}
    for x in cuts:
        by_list.setdefault(x.get("list") or "?", []).append({"category": x.get("category"), "marks": x.get("marks")})
    events = [e for e in mem["exam"]["key_events"] if str(cycle) in str(e.get("cycle") or "")
              or (e.get("date") or "").startswith(str(cycle))][:10]
    return {
        "cycle": c.get("cycle"), "pattern": c.get("pattern"), "vacancies": c.get("vacancies"),
        "applicants": c.get("applicants"), "selected": c.get("selected"),
        "tier1_cutoffs_by_list": by_list or None, "normalisation": c.get("normalization"),
        "timeline": c.get("timeline"), "events": events, "gaps": c.get("gaps"),
        "guess_expected_value": mem["exam"]["guess_ev"],
        "seconds_per_question_2026": B.seconds_per_question(), "cycles_known": known,
    }


# ------------------------------------------------------------------ resources
def _data_text(name: str) -> str:
    return resources.files("trinity.data").joinpath(name).read_text(encoding="utf-8")


@mcp.resource("trinity://coverage", title="What the data can and cannot see", mime_type="text/markdown")
def coverage() -> str:
    """Scope, sample sizes and blind spots of Trinity's ledger."""
    mem = M.memory()
    lines = ["# Trinity coverage", "", mem["scope"], "", mem["caveat"], "", "| section | base | effective topics |",
             "|---|---|---:|"]
    for s, v in mem["sections"].items():
        lines.append(f"| {v['name']} | {v['base']} | {v['effective_topics']} |")
    cnt = mem["counts"]
    lines += ["", f"Items: {cnt['items']} (live {cnt['live']}, with recorded keys {cnt['answered']})."]
    return "\n".join(lines)


@mcp.resource("trinity://audit", title="How the source labels were corrected", mime_type="text/markdown")
def audit() -> str:
    """Bernoulli's audit of the source dataset: relabelled and excluded items, and why."""
    return _data_text("AUDIT.md")


@mcp.resource("trinity://topics", title="Topic ids", mime_type="application/json")
def topics() -> str:
    """Every topic id with its name, section and whether past sittings observed it."""
    rows = [{"id": k, "name": v["name"], "section": v["section"], "observed": bool(v.get("telemetry"))}
            for k, v in sorted(M.memory()["topics"].items())]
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
# Prompts carry the whole brief inside the message, so a model that cannot call tools still gets it.
@mcp.prompt(title="Esidisi: study notes")
def notes(topic: str) -> str:
    """Revision notes for one SSC CGL topic, grounded in past papers."""
    return f"Write SSC CGL study notes on: {topic}\n\n" + FO.brief(topic, "notes", 4)


@mcp.prompt(title="Esidisi: practice drill")
def drill(topic: str, n: str = "5") -> str:
    """Practice questions modelled on real past items, with answers and traps."""
    k = int(n) if str(n).isdigit() else 5
    return f"Make a practice drill of {k} questions on: {topic}\n\n" + FO.brief(topic, "drill", 4, k)


@mcp.prompt(title="Esidisi: clear a doubt")
def doubt(question: str) -> str:
    """Answer a doubt, then show the trap and a real past question on the same idea."""
    return f"My doubt: {question}\n\n" + FO.brief(question, "doubt", 3)


@mcp.prompt(title="Esidisi: study plan")
def plan(weeks: str = "8", hours_per_day: str = "4") -> str:
    """A ranked, scheduled plan built from what past sittings contained."""
    return (f"Build my SSC CGL Tier-I plan: {weeks} weeks, {hours_per_day} hours a day.\n\n" + FO.exam_brief("plan"))


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_request):
    """Liveness probe for hosts (Render, Fly, Spaces). Touches the ledger so a broken data file fails it."""
    from starlette.responses import JSONResponse
    return JSONResponse({"ok": True, "version": __version__, "topics": len(M.memory()["topics"])})


def main() -> None:
    # A host that sets $PORT (Render, Railway, Fly, Cloud Run, Spaces) gets HTTP on 0.0.0.0 with no flags.
    env_port = os.environ.get("PORT")
    ap = argparse.ArgumentParser(prog="trinity", description="Trinity MCP server for SSC CGL")
    ap.add_argument("--http", action="store_true", default=bool(env_port),
                    help="serve Streamable HTTP instead of stdio (implied when $PORT is set)")
    ap.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0" if env_port else "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(env_port or 8000))
    ap.add_argument("--brief", metavar="QUERY", help="print a brief for QUERY and exit")
    ap.add_argument("--intent", default="notes", choices=FO.INTENTS)
    ap.add_argument("--depth", type=int, default=3)
    a = ap.parse_args()
    if a.brief is not None:
        print(FO.brief(a.brief, a.intent, a.depth))
        return
    if a.http:
        # Stateless + JSON: every request stands alone, so restarts, cold starts and multiple
        # instances never strand a client on a dead session id. Trinity keeps no per-client state.
        mcp.run(transport="streamable-http", host=a.host, port=a.port,
                stateless_http=True, json_response=True)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
