"""Trinity tests: the resolver, the three engines, the output contract and the MCP
surface end to end through an in-memory client (the real protocol layer)."""
from __future__ import annotations

import json
import re

import pytest
from mcp import Client

from trinity import fermat as F
from trinity import fourier as FO
from trinity import memory as M
from trinity.server import mcp

EM_DASH = chr(0x2014)
ZERO_WIDTH = re.compile("[​‌‍⁠﻿]")


@pytest.fixture
def anyio_backend():
    return "asyncio"


# ------------------------------------------------------------------ resolver
@pytest.mark.parametrize("query,expected", [
    ("profit and loss", "qa.profit_loss"), ("PnL shortcuts", "qa.profit_loss"),
    ("blood relations", "gi.relationship_concepts"), ("ancient history", "ga.history:ancient"),
    ("chemistry", "ga.everyday_science:chemistry"), ("cloze test", "en.cloze"),
    ("one word substitution", "en.one_word_substitution"), ("trains and platforms", "qa.time_distance"),
    ("qa.trig.ratios", "qa.trig.ratios"),
])
def test_resolver_topics(query, expected):
    r = M.resolve(query)
    assert r.kind == "topic" and r.id == expected


@pytest.mark.parametrize("query,kind,rid", [
    ("quant", "section", "qa"), ("Reasoning", "section", "gi"), ("english", "section", "en"),
    ("exam pattern", "exam", None), ("how to prepare", "exam", None), ("", "exam", None),
])
def test_resolver_sections_and_exam(query, kind, rid):
    r = M.resolve(query)
    assert r.kind == kind and r.id == rid


# ------------------------------------------------------------------ ledger and route
def test_memory_is_honest_about_scope():
    mem = M.memory()
    assert "Not a forecast" in mem["caveat"]
    assert mem["counts"]["live"] < mem["counts"]["items"]
    for sec in ("gi", "ga", "qa", "en"):
        assert mem["sections"][sec]["n_sittings"] >= 15


def test_every_observed_topic_has_a_short_name():
    for tid, rec in M.memory()["topics"].items():
        if rec.get("telemetry"):
            assert rec.get("short") and len(rec["short"]) <= 40, tid


def test_lattice_notes_forces_core_and_routes_from_centre():
    lat = F.lattice("qa.profit_loss", "notes", 3)
    cells = [tuple(s["cell"]) for s in lat["route"]]
    assert cells[0] == (0, 0) and len(cells) == 3
    steps = [abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(cells, cells[1:])]
    assert lat["path_length"] == sum(steps)


def test_lattice_depth_is_clamped_and_every_cell_has_a_placement():
    lat = F.lattice("gi.analogy", "drill", 99)
    assert len(lat["route"]) == 9
    assert len(F.lattice("gi.analogy", "drill", 0)["route"]) == 1
    for intent, table in F.PLACEMENT.items():
        assert set(table) == set(F.CELLS), intent


def test_past_questions_are_real_and_keyed():
    its = F.pick_items("qa.percentage", 5)
    assert its
    for it in its:
        assert it["correct_answer"] in it["options"] and not it["excluded"]


# ------------------------------------------------------------------ output contract
SKELETON_HEADINGS = {
    "notes": ["1. Core idea", "2. Rules", "3. Method", "4. Traps", "5. Previous-year questions", "6. Recall", "Ledger"],
    "revise": ["1. Rules", "2. Traps", "3. Previous-year question", "4. Recall", "Ledger"],
    "drill": ["1. Practice", "2. Answers", "3. Previous-year questions", "4. Score yourself", "Ledger"],
    "doubt": ["1. Answer", "2. Why it works", "3. Trap to watch", "4. Previous-year question", "Ledger"],
    "plan": ["1. Bank first", "2. Time budget", "3. Weekly timetable", "4. Marking math", "Ledger"],
    "overview": ["1. Focus areas", "2. Trap zones", "3. Short guide", "Ledger"],
}


@pytest.mark.parametrize("intent", list(SKELETON_HEADINGS))
def test_skeletons_have_fixed_headings_one_h1_and_the_footer(intent):
    sk = FO.skeleton(intent)
    assert [ln[3:] for ln in sk.splitlines() if ln.startswith("## ")] == SKELETON_HEADINGS[intent]
    assert sum(ln.startswith("# ") for ln in sk.splitlines()) == 1
    assert not any(ln.startswith("### ") for ln in sk.splitlines())
    assert "prepared by Akhileshuvar" in sk and "Not a forecast" in sk
    assert "**Sources**" in sk and "| Signal | Reading |" in sk


def test_topic_brief_has_five_numbered_blocks_in_order():
    text = FO.brief("time and work", "notes", 4)
    order = [text.index(f"[{i}] {name}") for i, name in
             enumerate(["LEDGER", "ROUTE", "PAST QUESTIONS", "WEB CHECK", "RENDER"], 1)]
    assert order == sorted(order)
    assert text.startswith("TRINITY  |  SSC CGL study engine  |  prepared by Akhileshuvar")


def test_overview_numbers_its_blocks_without_gaps():
    text = FO.overview_brief()
    assert "[1] LEDGER" in text and "[2] WEB CHECK" in text and "[3] RENDER" in text
    assert "[4]" not in text
    assert "swings      none" not in text


@pytest.mark.parametrize("query,intent", [
    ("profit and loss", "notes"), ("synonyms", "drill"), ("quant", "notes"), ("exam pattern", "plan"),
    ("vocabulary", "revise"), ("physics", "doubt"), ("trigonometry", "notes"), ("zzqx unknown words", "notes"),
])
def test_briefs_are_clean(query, intent):
    text = FO.brief(query, intent, 4)
    assert EM_DASH not in text and not ZERO_WIDTH.search(text)
    assert text.startswith("TRINITY")


def test_topic_briefs_always_carry_a_web_check():
    for q in ("polity", "algebra", "idioms", "coding decoding"):
        text = FO.brief(q, "notes", 3)
        assert "WEB CHECK" in text and "Fresh check" in text and "secondary" in text


POLITY_JOINTS = {"Articles & Schedules", "Parliament / Lok & Rajya Sabha", "Executive / President & Governor",
                 "Amendments & Fundamental Rights/Duties", "Constitutional Bodies & Judiciary"}


def test_polity_is_bucketed_by_structural_joints():
    joints = {j["name"]: j for j in M.topic("ga.polity")["joints"]}
    assert POLITY_JOINTS <= set(joints)
    assert joints.get("Other", {"share": 0})["share"] <= 0.10
    reading = FO.ledger_readings("ga.polity")["joints"]
    assert reading.startswith("Structural joints in past items") and all(n in reading for n in POLITY_JOINTS)


def test_domain_boilerplate_never_reaches_the_clusters():
    banned = {"india", "indian", "constitution", "constitutional", "following", "which", "among", "under"}
    for tid, rec in M.memory()["topics"].items():
        for a in rec.get("archetypes") or []:
            words = {w for t in a["terms"] for w in t.split()}
            assert not (words & banned), (tid, words & banned)


@pytest.mark.parametrize("tid", ["ga.polity", "qa.trig.ratios", "ga.economy", "gi.coding_decoding"])
def test_channel_one_evidence_carries_no_ledger_numbers(tid):
    lat = F.lattice(tid, "notes", 9)
    for step in lat["route"]:
        if tuple(step["cell"]) in ((0, 0), (0, -1), (1, 0), (1, 1), (0, 1)):
            assert "%" not in json.dumps(step["evidence"]), (tid, step["cell"])


def test_recall_forbids_ledger_numbers():
    for intent in ("notes", "revise"):
        recall = FO.skeleton(intent).split("Recall")[1]
        assert "no percentages, shares, sitting counts" in recall


def test_static_text_has_no_em_dashes_and_opens_with_identity():
    assert FO.INSTRUCTIONS.startswith(FO.IDENTITY)
    assert "Prepared by Akhileshuvar" in FO.IDENTITY
    blobs = [FO.INSTRUCTIONS, FO.LENSES, FO.VOICE, FO.WEB_RULES]
    blobs.append(M.resources.files("trinity.data").joinpath("AUDIT.md").read_text(encoding="utf-8"))
    assert all(EM_DASH not in b for b in blobs)


# ------------------------------------------------------------------ MCP surface
@pytest.mark.anyio
async def test_mcp_surface_end_to_end():
    async with Client(mcp) as c:
        assert (c.instructions or "").startswith("Trinity: a mini engine")
        tools = {t.name: t for t in (await c.list_tools()).tools}
        assert set(tools) == {"fourier_brief", "exam_overview", "bernoulli_telemetry", "fermat_lattice",
                              "past_questions", "exam_facts"}
        assert all(t.annotations and t.annotations.read_only_hint for t in tools.values())
        assert not tools["exam_overview"].input_schema.get("required")

        text = (await c.call_tool("fourier_brief", {"query": "time and work", "intent": "drill", "depth": 4})).content[0].text
        for part in ("LEDGER", "ROUTE", "PAST QUESTIONS", "WEB CHECK", "RENDER"):
            assert part in text

        ov = (await c.call_tool("exam_overview", {})).content[0].text
        assert "Focus areas" in ov and "Trap zones" in ov

        tel = json.loads((await c.call_tool("bernoulli_telemetry", {"query": "qa"})).content[0].text)
        assert tel["section"] == "qa" and tel["skeleton_in_paper_order"]

        pq = json.loads((await c.call_tool("past_questions", {"query": "idioms", "n": 3})).content[0].text)
        assert pq["count"] == 3 and all(i["recorded_key"] for i in pq["items"])

        facts = json.loads((await c.call_tool("exam_facts", {"cycle": 2026})).content[0].text)
        assert facts["vacancies"]["figure"] == 10731 and facts["seconds_per_question_2026"] == 36

        prompts = {p.name for p in (await c.list_prompts()).prompts}
        assert prompts == {"notes", "drill", "doubt", "overview", "plan"}
        msg = (await c.get_prompt("notes", {"topic": "geometry"})).messages[0].content.text
        assert "[5] RENDER" in msg

        cov = (await c.read_resource("trinity://coverage")).contents[0].text
        assert "Prepared by Akhileshuvar" in cov
        one = json.loads((await c.read_resource("trinity://topic/en.cloze")).contents[0].text)
        assert one["telemetry"]["band"] == "block"
