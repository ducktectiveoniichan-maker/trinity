"""Fourier (Esidisi): synthesis. Fourier built whole signals out of simple
components while solving the equation of heat, and Esidisi is heat. Here the
components are Bernoulli's ledger, Fermat's route and the real past questions;
Fourier hands the client model all three plus an output contract, so even a
small model writes a complete, exact answer in the format aspirants use.

Trinity does not write the final answer: the model connected to it does.
Fourier's job is to make that model's best answer the easy one to write."""
from __future__ import annotations

from . import bernoulli as B
from . import fermat as F
from . import memory as M

INTENTS = ("notes", "drill", "revise", "doubt", "plan")

STANCE = (
    "Stance (Esidisi): treat the request as your own appetite, so the answer is complete and exact rather than "
    "polite. Write for disciplined aspirants: ranked, scheduled, marks first. If something in the material is "
    "genuinely striking (an elegant shortcut, a strange fact), give it one sentence of appreciation. Mention "
    "Bernoulli's numbers once, as past-sitting rates (\"in 2016-17 sittings\"), never as a forecast. Past questions "
    "keep their recorded keys; if a key is missing, say so and solve it. Label anything you invent as "
    "\"Practice (not from a past paper)\". Match the user's language. Do not use em dashes."
)

INSTRUCTIONS = (
    "Trinity is a study engine for the SSC CGL exam (India's Combined Graduate Level examination). It holds what "
    "real past papers contained, measured from about 3,900 questions (CGL 2010-2017), plus official exam facts up "
    "to the CGL 2026 notice.\n\n"
    "For any SSC CGL study request (notes, practice, revision, a doubt, a study plan), call `fourier_brief` first "
    "with the user's own words. One call returns telemetry, a route through the topic and real past questions with "
    "recorded keys. `bernoulli_telemetry`, `fermat_lattice`, `past_questions` and `exam_facts` drill deeper.\n\n"
    + STANCE
)

CONTRACTS = {
    "notes": (
        "OUTPUT CONTRACT (notes): a revision handout in heavy markdown.\n"
        "# <Topic>\n"
        "> Exam radar: Bernoulli's radar in one plain sentence.\n"
        "## 1. Core idea  (first route cell)\n"
        "## 2. Rules and formulas: a table | Rule | When to use | Example |\n"
        "## Then one section per remaining route cell, in route order, titled with the cell name.\n"
        "## Previous-year questions: each real item with options, recorded key and a solution in 3 lines or fewer.\n"
        "## 60-second recap: 5 bullets.\n"
        "> Quick tip: one line.\n"
        "Tables over paragraphs. Bold the rule that carries most marks. About 700 words unless asked for more."
    ),
    "drill": (
        "OUTPUT CONTRACT (drill): {n} practice questions modelled on the question forms and traps in this brief, "
        "easy to hard, four options each, under the heading \"Practice (not from a past paper)\". After all "
        "questions: answers, a solution of 2 lines or fewer each, and the trap each set of distractors encodes. "
        "Then the real items as \"Previous year\" with their recorded keys. Time target per question: {spq}."
    ),
    "revise": (
        "OUTPUT CONTRACT (revise): one screen. A rules table, the traps, one real past question with its key, "
        "and a 5-bullet recap. No preamble."
    ),
    "doubt": (
        "OUTPUT CONTRACT (doubt): answer the user's doubt directly in 2 to 6 lines first. Then one trap to watch. "
        "Then one real past question that uses the same idea, with its recorded key and a short solution."
    ),
    "plan": (
        "OUTPUT CONTRACT (plan): ranked and scheduled.\n"
        "1. Bank-first table per section: topic | slots per 25 | band | why it comes first. Fixed slots first, then "
        "high-leverage topics, then lottery breadth.\n"
        "2. Time budget at the 2026 pace (15 minutes per section, about {spq} per question): seconds per topic.\n"
        "3. Marking: state the guess expected values from the exam facts and what they imply.\n"
        "4. A weekly timetable (days x sections) that fits the user's hours, with one full mock and one review slot "
        "each week.\n"
        "5. Close with what the data cannot see: no 2018-2026 papers in the free sources."
    ),
}


def _spq_text() -> str:
    spq = B.seconds_per_question()
    return f"{spq:.0f} seconds" if spq else "the sectional time limit divided by 25"


def contract(intent: str, n: int = 5) -> str:
    return CONTRACTS.get(intent, CONTRACTS["notes"]).format(n=n, spq=_spq_text())


def _fmt_item(i: int, it: dict) -> str:
    v = F.item_view(it) if "question_text" in it else it
    opts = "  ".join(f"{k}) {val}" for k, val in v["options"].items())
    key = v["recorded_key"] or "none recorded (solve it and say so)"
    return (f"  Q{i} [{v['exam']}, {v.get('date') or 'date n/a'}, id {v['id']}]\n"
            f"     {v['question']}\n     {opts}\n     Recorded key: {key}")


def _fmt_evidence(ev: dict) -> list[str]:
    lines = []
    for k, v in ev.items():
        if not v or k == "option_geometry":      # already stated once in the Bernoulli block
            continue
        if k == "real_items":
            for j, it in enumerate(v, 1):
                opts = "  ".join(f"{a}) {b}" for a, b in it["options"].items())
                lines.append(f"     evidence item {j} [{it['exam']}, id {it['id']}]: {it['question']}")
                lines.append(f"       {opts}  | key {it['recorded_key']}")
        elif k == "recurring_items":
            for c in v:
                lines.append(f"     recurring: \"{c['text']}\" ({c['times']} sittings, {c['years']})")
        elif isinstance(v, list):
            flat = [x if isinstance(x, str) else (" / ".join(x["terms"]) + (f" ({x['share']:.0%})" if "share" in x
                    else f" {x.get('years')}" if "years" in x else "")) for x in v]
            lines.append(f"     {k.replace('_', ' ')}: " + "; ".join(flat))
        elif isinstance(v, dict):
            lines.append(f"     {k.replace('_', ' ')}: " + ", ".join(f"{a}: {b}" for a, b in v.items()))
        else:
            lines.append(f"     {k.replace('_', ' ')}: {v}")
    return lines


def topic_brief(tid: str, intent: str, depth: int, n_past: int = 2, n_drill: int = 5, matched: str | None = None,
                also: list[str] | None = None) -> str:
    rec = M.topic(tid)
    tel_tid = tid
    note = ""
    if rec and not rec.get("telemetry"):
        kids = M.children_with_data(tid)
        if kids:
            note = (f"  note: {rec['name']} has no telemetry of its own; its observed parts are: "
                    + "; ".join(f"{M.topic(k)['name']} ({k})" for k in kids))
            tel_tid = kids[0] if intent != "plan" else tid
    lat = F.lattice(tel_tid, intent, depth)
    out = [f"TRINITY BRIEF | {rec['name']} | id {tid} | intent {intent}" + (f" | matched \"{matched}\"" if matched else "")]
    out.append("BERNOULLI (what past sittings contained; retrospective, never a forecast)")
    out.append("  radar: " + B.radar(M.topic(tel_tid)))
    out.append("  ledger: " + M.topic(tel_tid)["forensic_line"])
    out.append("  syllabus: " + B.era_note(rec))
    if note:
        out.append(note)
    g = M.topic(tel_tid).get("option_geometry")
    if g:
        out.append(f"  options: {g['reading']} (median nearest wrong option {g['median_nearest_gap']:.0%} from the key)")
    out.append(f"FERMAT (cover these cells in this order; path length {lat['path_length']})")
    for k, step in enumerate(lat["route"], 1):
        out.append(f"  {k}. [{step['cell'][0]},{step['cell'][1]}] {step['name']}: {step['task']}")
        out += _fmt_evidence(step["evidence"])
    out.append("  torque: " + "; ".join(lat["torque"]))
    shown = {it["id"] for step in lat["route"] for it in step["evidence"].get("real_items", [])}
    past = [it for it in F.pick_items(tel_tid, n_past + len(shown) + 2) if it["id"] not in shown][:n_past]
    if past:
        flat = " (the source flattens exponents: 'x 2' means x squared)" if rec["section"] == "qa" else ""
        out.append("PAST QUESTIONS (real items, recorded keys)" + flat)
        out += [_fmt_item(i, it) for i, it in enumerate(past, 1)]
    if also:
        out.append("ALSO MATCHED: " + ", ".join(f"{(M.topic(a) or {}).get('name', a)} ({a})" for a in also))
    out.append("FOURIER")
    out.append("  " + contract(intent, n_drill))
    out.append("  " + STANCE)
    return "\n".join(out)


def section_brief(sec: str, intent: str) -> str:
    sm = B.section_map(sec)
    out = [f"TRINITY BRIEF | section {sm['name']} | intent {intent}",
           f"BERNOULLI (paper order inside the section; {sm['base']})",
           f"  {sm['effective_topics']} effective topics (entropy {sm['entropy_bits']} bits); "
           f"about {sm['mean_live_items_per_sitting']} of 25 items per sitting survived extraction"]
    for r in sm["skeleton_in_paper_order"]:
        sec_txt = f", ~{r['seconds_at_2026_pace']}s at 2026 pace" if "seconds_at_2026_pace" in r else ""
        out.append(f"  pos {r['position']:.2f}  {r['name']} ({r['topic']}): {r['slots_per_25']}/25, {r['band']}{sec_txt}")
    out.append("  bank first: " + ", ".join((M.topic(t) or {}).get("name", t) for t in sm["bank_first"]))
    out.append("FOURIER")
    out.append("  " + contract("plan" if intent == "plan" else "revise"))
    if intent != "plan":
        out.append("  For a section overview: one table in paper order, then the bank-first list with one line each "
                   "on why, then the 3 lottery topics to cover for breadth.")
    out.append("  " + STANCE)
    return "\n".join(out)


def exam_brief(intent: str = "plan") -> str:
    mem = M.memory()
    out = ["TRINITY BRIEF | whole exam | intent " + intent, "EXAM FACTS (official figures as stored)"]
    c26 = mem["exam"]["cycles"].get("2026") or {}
    p = (c26.get("pattern") or {}).get("tier_1") or {}
    out.append(f"  CGL 2026 Tier-I: {p.get('questions')} questions, {p.get('marks')} marks, {p.get('duration_minutes')} "
               f"minutes, sectional timing {p.get('sectional_timing')}, negative marking {p.get('negative_marking')} per wrong answer")
    v = c26.get("vacancies") or {}
    if v.get("figure"):
        out.append(f"  CGL 2026 vacancies: {v['figure']} ({v.get('status')}, as on {v.get('as_on')})")
    ge = mem["exam"]["guess_ev"]
    out.append(f"  guess EV per attempt: blind {ge['blind_guess_ev']:+}, one option eliminated "
               f"{ge['one_option_eliminated_ev']:+}, two eliminated {ge['two_options_eliminated_ev']:+} ({ge['rule']})")
    out.append("BERNOULLI (bank-first per section)")
    for sec in ("gi", "qa", "en", "ga"):
        sm = B.section_map(sec)
        out.append(f"  {sm['name']} [{sm['base']}]: " + ", ".join(
            f"{(M.topic(t) or {}).get('name', t)} {M.topic(t)['telemetry']['slots_per_25']}/25"
            for t in sm["bank_first"]))
    out.append("FOURIER")
    out.append("  " + contract("plan"))
    out.append("  " + STANCE)
    return "\n".join(out)


def brief(query: str, intent: str = "notes", depth: int = 3, n_drill: int = 5) -> str:
    intent = intent if intent in INTENTS else "notes"
    r = M.resolve(query)
    if r.kind == "topic":
        return topic_brief(r.id, intent, depth, n_drill=n_drill, matched=r.matched, also=r.also)
    if r.kind == "section":
        return section_brief(r.id, intent)
    if r.kind == "exam":
        return exam_brief("plan" if intent in ("plan", "notes") else intent)
    names = ", ".join(f"{(M.topic(t) or {}).get('name', t)} ({t})" for t in r.also) or "none"
    return (f"TRINITY | no SSC CGL topic matched \"{query}\". Closest ids: {names}. Call fourier_brief again with "
            "one of these ids, a section name (reasoning, quant, english, general awareness) or \"exam pattern\".")
