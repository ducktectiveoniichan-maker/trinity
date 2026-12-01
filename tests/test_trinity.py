"""Trinity tests: the resolver, the three engines, and the MCP surface end to end
through an in-memory client (the real protocol layer, no subprocess)."""
from __future__ import annotations

import json

import pytest
from mcp import Client

from trinity import fermat as F
from trinity import fourier as FO
from trinity import memory as M
from trinity.server import mcp

EM_DASH = chr(0x2014)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.parametrize("query,expected", [
    ("profit and loss", "qa.profit_loss"),
    ("PnL shortcuts", "qa.profit_loss"),
    ("blood relations", "gi.relationship_concepts"),
    ("ancient history", "ga.history:ancient"),
    ("chemistry", "ga.everyday_science:chemistry"),
    ("cloze test", "en.cloze"),
    ("one word substitution", "en.one_word_substitution"),
    ("trains and platforms", "qa.time_distance"),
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


def test_memory_is_honest_about_scope():
    mem = M.memory()
    assert "Not a forecast" in mem["caveat"]
    assert mem["counts"]["live"] < mem["counts"]["items"]          # junk was excluded, not hidden
    for sec in ("gi", "ga", "qa", "en"):
        assert mem["sections"][sec]["n_sittings"] >= 15


def test_lattice_notes_forces_core_and_routes_from_centre():
    lat = F.lattice("qa.profit_loss", "notes", 3)
    cells = [tuple(s["cell"]) for s in lat["route"]]
    assert cells[0] == (0, 0) and len(cells) == 3
    steps = [abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(cells, cells[1:])]
    assert lat["path_length"] == sum(steps)


def test_lattice_depth_is_clamped():
    assert len(F.lattice("gi.analogy", "drill", 99)["route"]) == 9
    assert len(F.lattice("gi.analogy", "drill", 0)["route"]) == 1


def test_past_questions_are_real_and_keyed():
    its = F.pick_items("qa.percentage", 5)
    assert its, "expected real percentage items"
    for it in its:
        assert it["correct_answer"] in it["options"]
        assert not it["excluded"]


@pytest.mark.parametrize("query,intent", [
    ("profit and loss", "notes"), ("synonyms", "drill"), ("quant", "notes"), ("exam pattern", "plan"),
    ("vocabulary", "revise"), ("physics", "doubt"), ("zzqx unknown words", "notes"),
])
def test_briefs_render_without_em_dashes(query, intent):
    text = FO.brief(query, intent, 3)
    assert EM_DASH not in text
    assert text.startswith("TRINITY")


def test_static_text_has_no_em_dashes():
    blobs = [FO.INSTRUCTIONS, FO.STANCE, *FO.CONTRACTS.values()]
    blobs.append(open(M.resources.files("trinity.data").joinpath("AUDIT.md"), encoding="utf-8").read())
    assert all(EM_DASH not in b for b in blobs)


@pytest.mark.anyio
async def test_mcp_surface_end_to_end():
    async with Client(mcp) as c:
        assert "fourier_brief" in (c.instructions or "")
        tools = {t.name: t for t in (await c.list_tools()).tools}
        assert set(tools) == {"fourier_brief", "bernoulli_telemetry", "fermat_lattice", "past_questions",
                              "exam_facts"}
        assert all(t.annotations and t.annotations.read_only_hint for t in tools.values())

        brief = await c.call_tool("fourier_brief", {"query": "time and work", "intent": "drill", "depth": 4})
        text = brief.content[0].text
        for part in ("BERNOULLI", "FERMAT", "PAST QUESTIONS", "FOURIER"):
            assert part in text

        tel = json.loads((await c.call_tool("bernoulli_telemetry", {"query": "qa"})).content[0].text)
        assert tel["section"] == "qa" and tel["skeleton_in_paper_order"]

        pq = json.loads((await c.call_tool("past_questions", {"query": "idioms", "n": 3})).content[0].text)
        assert pq["count"] == 3 and all(i["recorded_key"] for i in pq["items"])

        facts = json.loads((await c.call_tool("exam_facts", {"cycle": 2026})).content[0].text)
        assert facts["vacancies"]["figure"] == 10731
        assert facts["seconds_per_question_2026"] == 36

        prompt = await c.get_prompt("notes", {"topic": "geometry"})
        assert "TRINITY BRIEF" in prompt.messages[0].content.text

        cov = await c.read_resource("trinity://coverage")
        assert "Not a forecast" in cov.contents[0].text
        one = json.loads((await c.read_resource("trinity://topic/en.cloze")).contents[0].text)
        assert one["telemetry"]["band"] == "block"
