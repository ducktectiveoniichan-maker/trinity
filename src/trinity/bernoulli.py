"""Bernoulli (Wamuu): reads the precomputed ledger and says what past sittings
actually contained. Named for Jacob Bernoulli's law of large numbers (a topic
either appears in a sitting or it does not: a Bernoulli trial) and for Daniel
Bernoulli's fluids, because Wamuu is wind. Never a prophet: every number here
is a rate over sittings that already happened."""
from __future__ import annotations

import re

from . import memory as M

BAND_WORDS = {
    "fixed-slot": "about the same count every sitting (a fixed slot in the setter's template)",
    "steady": "varies a little from sitting to sitting",
    "lottery": "swings from sitting to sitting",
    "block": "arrives as a block of about {wp} questions, or not at all",
}


def where(pos: float) -> str:
    return "near the start of the section" if pos < 0.25 else "mid-section" if pos < 0.6 else "near the end of the section"


def base_of(sec: str) -> str:
    s = M.memory()["sections"].get(sec)
    return s["base"] if s else "CGL 2016-17 Tier-I"


def radar(rec: dict) -> str:
    tel = rec.get("telemetry")
    sec = rec.get("section", "")
    if not tel:
        return (f"No observation of this topic in the sampled Tier-I sittings ({base_of(sec)}). "
                "A gap in the sample, not proof that SSC never asks it.")
    band = BAND_WORDS.get(tel["band"], tel["band"]).format(wp=round(tel["when_present"]))
    line = (f"About {tel['slots_per_25']:.1f} of 25 {M.SECTIONS.get(tel['section'], tel['section'])} questions per "
            f"sitting (90% interval {tel['ci90'][0]:.2f} to {tel['ci90'][1]:.2f}), present in {tel['sittings_present']} of "
            f"{tel['n_sittings']} sittings; {band}; usually {where(tel['position'])}.")
    by = tel.get("by_year") or {}
    if len(by) == 2:
        (y1, a), (y2, b) = sorted(by.items())
        if abs(a - b) >= 0.75:
            line += f" It moved between years: {a:g} per 25 in {y1}, {b:g} in {y2}."
    return line + f" Base: {base_of(tel['section'])}."


def era_note(rec: dict) -> str:
    bits = []
    if rec.get("first_listed"):
        bits.append(f"listed since the {rec['first_listed'].replace('-notice', '').replace('-t2', ' Tier-II')} notice")
    if rec.get("added_or_named_in") and str(rec.get("added_or_named_in")) not in str(rec.get("first_listed")):
        bits.append(f"named or added in the {rec['added_or_named_in']} syllabus")
    if rec.get("removed_in"):
        bits.append(f"removed in the {rec['removed_in']} syllabus")
    elif rec.get("first_listed") or rec.get("added_or_named_in"):
        bits.append(f"no removal recorded through the {rec.get('last_notice', 2026)} notice")
    if rec["id"] == "ga.static_gk":
        bits.append("a Trinity grouping, not an official heading")
    return "; ".join(bits) if bits else "syllabus history not recorded for this id"


def telemetry(tid: str) -> dict:
    rec = M.topic(tid)
    if rec is None:
        return {"error": f"unknown topic id {tid!r}"}
    tel = rec.get("telemetry")
    names = lambda ids: [{"id": i, "name": (M.topic(i) or {}).get("name", i)} for i in ids]  # noqa: E731
    out = {
        "id": tid, "name": rec["name"], "section": rec["section"],
        "radar": radar(rec), "forensic_line": rec["forensic_line"], "syllabus": era_note(rec),
        "items_in_bank": rec.get("n_items"), "answered_in_bank": rec.get("n_answered"),
    }
    if tel:
        out["telemetry"] = {k: tel[k] for k in ("slots_per_25", "ci90", "sittings_present", "n_sittings",
                                                "presence_laplace", "dispersion", "band", "when_present",
                                                "position", "by_year", "leverage") if k in tel}
    if rec.get("repeat_rate") is not None:
        out["repeat_rate_across_sittings"] = rec["repeat_rate"]
    if rec.get("option_geometry"):
        out["option_geometry"] = rec["option_geometry"]
    if rec.get("archetypes"):
        out["archetypes"] = [{"terms": a["terms"][:5], "share": a["share"], "years": a["years"]}
                             for a in rec["archetypes"]]
    if rec.get("coupling"):
        out["coupling"] = rec["coupling"][:3]
    if rec.get("drift"):
        out["drift_2011_to_2016_17"] = rec["drift"]
    if rec.get("tier2_2016"):
        out["tier2_2016_share"] = rec["tier2_2016"]
    if rec.get("prerequisites"):
        out["prerequisites"] = names(rec["prerequisites"])
    if rec.get("unlocks"):
        out["unlocks"] = names(rec["unlocks"])
    if rec.get("similar"):
        out["similar_topics"] = [{"id": s["topic"], "name": (M.topic(s["topic"]) or {}).get("name", s["topic"]),
                                  "sim": s["sim"]} for s in rec["similar"][:3]]
    if not tel:
        kids = M.children_with_data(tid)
        if kids:
            out["observed_children"] = [{"id": k, "radar": radar(M.topic(k))} for k in kids]
    out["caveat"] = M.memory()["caveat"]
    return out


def seconds_per_question() -> float | None:
    p = ((M.memory()["exam"]["cycles"].get("2026") or {}).get("pattern") or {}).get("tier_1") or {}
    m = re.search(r"(\d+)\s*minutes per subject", str(p.get("sectional_timing") or ""))
    return int(m.group(1)) * 60 / 25 if m else None


def section_map(sec: str) -> dict:
    s = M.memory()["sections"].get(sec)
    if not s:
        return {"error": f"unknown section {sec!r}; use one of {list(M.SECTIONS)}"}
    spq = seconds_per_question()
    rows = []
    for r in s["skeleton"]:
        row = {"topic": r["topic"], "name": r["name"], "slots_per_25": r["slots"], "band": r["band"],
               "position": r["position"]}
        if spq:
            row["seconds_at_2026_pace"] = round(r["slots"] * spq)
        rows.append(row)
    return {"section": sec, "name": s["name"], "base": s["base"], "entropy_bits": s["entropy_bits"],
            "effective_topics": s["effective_topics"], "mean_live_items_per_sitting": s["mean_live_items"],
            "skeleton_in_paper_order": rows, "bank_first": s["bank_first"],
            "seconds_per_question_2026": spq,
            "reading": ("Paper order is the mean position of each topic inside the section. Bank-first ranks slots "
                        "weighted by how reliably they recur. Effective topics is 2 to the power of the section's "
                        "Shannon entropy: how many equally likely topics would make the section this unpredictable.")}
