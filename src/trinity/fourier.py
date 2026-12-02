"""Fourier (Esidisi): synthesis. Fourier built whole signals out of simple
parts while solving the equation of heat, and Esidisi is heat.

Trinity does not write the final answer; the connected model does. Fourier
hands it five blocks in a fixed order, and the model renders them into two
channels:

    [1] LEDGER         what past sittings measured (Bernoulli)
    [2] ROUTE          which angles to cover and where each one goes (Fermat)
    [#] PAST QUESTIONS real items with recorded keys
    [#] WEB CHECK      searches the model runs itself; the ledger ends in 2017
    [#] RENDER         the exact output skeleton, the three lenses, the voice

    Channel 1  the study notes: fixed numbered sections, the same every time
    Channel 2  the Ledger: candid commentary on the ground truth, never a forecast

The full specification is docs/OUTPUT_SPEC.md."""
from __future__ import annotations

from . import bernoulli as B
from . import fermat as F
from . import memory as M

INTENTS = ("notes", "drill", "revise", "doubt", "plan")

IDENTITY = ("Trinity: a mini engine dedicated to fetching SSC CGL study topics in a notes-friendly format for "
            "aspirants, running on measured CGL data. Prepared by Akhileshuvar.")

SECTION_SHORT = {"gi": "Reasoning", "qa": "Quant", "en": "English", "ga": "General Awareness"}
PATTERN_LABEL = {"fixed-slot": "Fixed slot", "steady": "Steady", "lottery": "Swings", "block": "Block"}


def maths(text: str) -> str:
    """Rendered lines follow the Unicode-maths rule."""
    return text.replace("rho -", "ρ −").replace("rho ", "ρ ")


SEARCH_SECTION = {"gi": "reasoning", "ga": "general awareness", "qa": "quantitative aptitude", "en": "english"}

INSTRUCTIONS = (
    IDENTITY + "\n\n"
    "What it holds: a ledger measured from 3,930 real CGL questions (2010-2017), with how often each topic appeared "
    "across sittings, where it sat in the paper and which topics traded places, plus official exam facts up to the "
    "CGL 2026 notice.\n\n"
    "How to use it:\n"
    "- Any SSC CGL topic (notes, practice, revision, a doubt): call `fourier_brief` with the user's own words.\n"
    "- The whole exam at once, no topic needed: call `exam_overview`.\n"
    "- Every brief ends with a WEB CHECK. Run it with your web search: the ledger ends in 2017 and the web carries "
    "2018 onwards. Without web search, say so in the Fresh check row.\n"
    "- Render the brief exactly as its RENDER block specifies. The skeleton is fixed on purpose: readers revise "
    "from the same layout every time.\n\n"
    "Never forecast. The ledger records what has appeared, not what will."
)

LENSES = (
    "Three lenses, applied together, never as headings:\n"
    "  Scientific: every rule carries its reason in a few words; compute numbers, never recall them; units on every "
    "quantity; every claim traces to this brief or a cited source.\n"
    "  Biological: one idea per section; 3 to 6 rows per table or list; plain words before symbols; Recall holds "
    "subject facts only, in the order taught, and never a ledger number (percentages, shares and sitting counts belong "
    "to Channel 2); one study block, sized in the radar line.\n"
    "  Aesthetic: exactly the headings in the skeleton, in that order; one H1; no H3 or deeper; tables of 2 or 3 "
    "columns unless the skeleton says otherwise; table cells under 30 words; bold only the key rule, question "
    "labels and keys; maths in plain "
    "Unicode (sin²θ, √3, ×, ÷, −), never LaTeX; the same decimal places within a column; no emoji, no exclamation "
    "marks, no opening or closing pleasantries, no em dashes."
)

VOICE = (
    "Voice (Esidisi): take the request as your own appetite, so the notes are exact, complete and unhurried, never a "
    "polite rubric. Channel 1 is clean study material; one sentence of it may say what is genuinely elegant about "
    "the topic. Channel 2, the Ledger, is where the voice lives: candid commentary addressed to the numbers, first "
    "person allowed, sideways and specific, claiming nothing the ledger rows do not show. Past tense for the ledger (\"has appeared in 18 of 20 sittings\"), never "
    "\"will appear\". Match the user's language."
)


def footer() -> str:
    n = M.memory()["counts"]["items"]
    return f"*Trinity, prepared by Akhileshuvar. Ledger: {n:,} real CGL questions, 2010-2017. Not a forecast.*"


RULE_HEADERS = {"qa": ("Rule", "Why it holds", "Use when"), "gi": ("Rule", "Why it holds", "Use when"),
                "en": ("Rule", "Correct example", "Common wrong form"), "ga": ("Fact", "Where it sits", "How it is asked")}
TRAP_HEADERS = ("Trap", "How it shows up", "5-second check")
FRESH = "<at most 40 words from the web check, numbers labelled secondary>"


def _row(cells) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def _table(headers, rows) -> str:
    return "\n".join([_row(headers), _row(["---"] * len(headers))] + [_row(r) for r in rows])


def _ledger(rows: list[tuple[str, str]], commentary: str) -> str:
    return ("---\n\n## Ledger\n" + _table(("Signal", "Reading"), rows) + f"\n\n{commentary}\n\n**Sources**\n"
            "1. <title>: <url>\n<every web source used, numbered; if no search ran: \"None: web search unavailable\">"
            f"\n\n{footer()}")


def skeleton(intent: str, n: int = 5, spq: float | None = None, ctx: dict | None = None) -> str:
    """The exact output. Lines without <...> are final and copied as written; ctx pre-fills everything the data
    already decides (title, radar, ledger readings, tables), so only judgement is left to the model."""
    ctx = ctx or {}
    spq = spq or 36
    title = ctx.get("title", "<short topic name>")
    radar = ctx.get("radar", "<the radar line in your words, past tense>.")
    rh = RULE_HEADERS.get(ctx.get("section"), RULE_HEADERS["qa"])
    led = ctx.get("ledger", {})
    L = lambda k: led.get(k, "<reading>")  # noqa: E731
    traps = _table(TRAP_HEADERS, [])
    pyq = ("**Q1.** <question> (<the item's label, as given>)\nA) <..>  B) <..>  C) <..>  D) <..>\n"
           "**Key: <letter>** (recorded). <solution in 1 to 3 lines>")
    recent = "<then one dated recent item from the web check, same format, marked \"memory-based, secondary\", if found>"
    if intent == "notes":
        return (
            f"# {title}\n> **Exam radar.** {radar} Study block: about 25 minutes.\n\n"
            "## 1. Core idea\n<2 to 4 sentences from first principles; one analogy line if the route sends [1,0] here>\n\n"
            "## 2. Rules\n" + _table(rh, []) + "\n<3 to 6 rows; bold the single highest-yield one>\n\n"
            "## 3. Method\n1. <step>\n2. <step>\n3. <step>\n<3 to 5 steps>\nShortcut: <one line, only if routed>\n"
            "Next level: <one line, only if routed>\n\n"
            "## 4. Traps\n" + traps + "\n<3 to 5 rows, built on the real options>\n\n"
            "## 5. Previous-year questions\n" + pyq + "\n<every real item in this format>\n" + recent + "\n\n"
            "## 6. Recall\n" + _table(("Prompt", "Answer"), []) + "\n<5 rows of subject facts from sections 1 to 4, "
            "in that order; no percentages, shares, sitting counts or any other ledger number>\n\n"
            "Revisit: day 1, day 3, day 7.\n\n"
            + _ledger([("Syllabus", L("syllabus")), ("Clustering", L("clustering")), ("Coupling", L("coupling")),
                       ("Joints", L("joints")), ("Fresh check", FRESH)], "<commentary: 2 to 4 sentences>")
        )
    if intent == "revise":
        return (
            f"# {title}: revision\n> **Exam radar.** {radar} Revision block: about 10 minutes.\n\n"
            "## 1. Rules\n" + _table(rh, []) + "\n<3 to 6 rows>\n\n"
            "## 2. Traps\n" + traps + "\n<2 to 4 rows>\n\n"
            "## 3. Previous-year question\n" + pyq + "\n\n"
            "## 4. Recall\n" + _table(("Prompt", "Answer"), []) + "\n<5 rows of subject facts; no percentages, "
            "shares, sitting counts or any other ledger number>\n\n"
            + _ledger([("Clustering", L("clustering")), ("Fresh check", FRESH)], "<commentary: 1 to 2 sentences>")
        )
    if intent == "drill":
        secs = int(round(n * spq))
        return (
            f"# {title}: practice drill\n> **Exam radar.** {radar} Time target: {n} questions in "
            f"{secs // 60}:{secs % 60:02d} at the 2026 pace.\n\n"
            "## 1. Practice\nPractice (not from a past paper), easy to hard.\n\n**P1.** <question>\n"
            f"A) <..>  B) <..>  C) <..>  D) <..>\n<{n} items, distractors built from the trap evidence; spread the "
            "keys across A to D, no letter more than twice>\n\n"
            "## 2. Answers\n" + _table(("#", "Key", "Working and the trap in the distractors"), [])
            + f"\n<{n} rows; working in 30 words or fewer>\n\n"
            "## 3. Previous-year questions\n" + pyq + "\n<every real item in this format>\n" + recent + "\n\n"
            "## 4. Score yourself\n" + _table(("Correct", "Next step"), []) + "\n<3 rows: full marks, one or two wrong, more>\n\n"
            + _ledger([("Clustering", L("clustering")), ("Joints", L("joints")), ("Fresh check", FRESH)],
                      "<commentary: 1 to 2 sentences>")
        )
    if intent == "doubt":
        return (
            f"# <the doubt, restated as one question>\n> **Exam radar.** {radar}\n\n"
            "## 1. Answer\n<2 to 6 lines, direct>\n\n"
            "## 2. Why it works\n<2 to 4 lines from first principles>\n\n"
            "## 3. Trap to watch\n" + traps + "\n<1 or 2 rows>\n\n"
            "## 4. Previous-year question\n" + pyq + "\n\n"
            + _ledger([("Clustering", L("clustering")), ("Fresh check", FRESH)], "<commentary: 1 sentence>")
        )
    if intent == "plan":
        bank = ctx.get("bank_rows") or []
        budget = ctx.get("budget_rows") or []
        marks = ctx.get("marking_rows") or []
        return (
            "# SSC CGL Tier-I plan: <weeks> weeks, <hours> hours a day\n"
            f"> **Exam facts.** {ctx.get('facts', '<the 2026 Tier-I pattern, one sentence>')}\n\n"
            "## 1. Bank first\n" + _table(("Section", "Topic", "Per 25", "Pattern"), bank)
            + ("" if bank else "\n<4 rows per section>") + "\n\n"
            "## 2. Time budget\n" + _table(("Section", "Seconds per question", "Bank-first seconds"), budget)
            + ("" if budget else "\n<4 rows>") + "\n\n"
            "## 3. Weekly timetable\n" + _table(("Day", "Block 1", "Block 2", "Block 3"), [])
            + "\n<7 rows fitted to the hours; one full mock and one review block each week>\n\n"
            "## 4. Marking math\n" + _table(("Attempt", "Expected marks"), marks) + ("" if marks else "\n<3 rows>") + "\n\n"
            + _ledger([("Syllabus", L("syllabus")), ("Template shifts", L("shifts")), ("Coupling", L("coupling")),
                       ("Fresh check", FRESH)], "<commentary: 2 to 3 sentences>")
        )
    focus = ctx.get("focus_rows") or []
    trapz = ctx.get("trap_rows") or []
    return (  # overview
        "# SSC CGL Tier-I: focus areas, traps and a short guide\n"
        f"> **What this is.** {ctx.get('what', 'A map of the Tier-I paper measured on real past sittings. <one sentence on the base>.')}\n\n"
        "## 1. Focus areas\n" + _table(("Section", "Bank first (per 25)", "Swings (per 25)"), focus)
        + ("" if focus else "\n<4 rows, one per section>") + "\n\n"
        "## 2. Trap zones\n" + _table(("Topic", "Trap", "Evidence"), trapz) + ("" if trapz else "\n<5 to 7 rows>") + "\n\n"
        "## 3. Short guide\n1. <step>\n<5 steps, each built on a row of the two tables above>\n\n"
        + _ledger([("Syllabus", L("syllabus")), ("Template shifts", L("shifts")), ("Coupling", L("coupling")),
                   ("Joints", L("joints")), ("Fresh check", FRESH)], "<commentary: 2 to 4 sentences>")
    )


def _indent(text: str, pad: str = "    ") -> str:
    return "\n".join(pad + line if line else "" for line in text.splitlines())


def render_block(intent: str, n: int = 5, ctx: dict | None = None) -> str:
    return ("[#] RENDER  (fill this skeleton: replace every <...>; every line without <...> is final, copy it exactly)\n"
            + _indent(skeleton(intent, n, B.seconds_per_question(), ctx)) + "\n\n" + _indent(LENSES) + "\n\n"
            + _indent(VOICE))


# ------------------------------------------------------------------ ledger lines
BAND_PHRASE = {"fixed-slot": "a fixed slot", "steady": "varying a little between sittings",
               "lottery": "swinging between sittings", "block": "as a block of about 5 when present"}


def radar_sentence(rec: dict) -> str:
    tel = rec.get("telemetry")
    sec_name = M.SECTIONS.get(rec["section"], rec["section"])
    if not tel:
        return (f"{rec['short']} was not observed in the sampled sittings ({B.base_of(rec['section'])}); "
                "the gap is in the sample, not proof it is never asked.")
    years = "2016" if B.base_of(tel["section"]).startswith("CGL 2016 ") else "2016-17"
    out = (f"{rec['short']} appeared in {tel['sittings_present']} of {tel['n_sittings']} CGL {years} Tier-I sittings, "
           f"about {tel['slots_per_25']:.1f} of 25 {sec_name} questions each, {BAND_PHRASE.get(tel['band'], tel['band'])}, "
           f"{B.where(tel['position']).replace('of the section', 'of the section')}.")
    by = tel.get("by_year") or {}
    if len(by) == 2:
        (y1, a), (y2, b) = sorted(by.items())
        if abs(a - b) >= 0.75:
            out += f" It moved from {a:.2f} ({y1}) to {b:.2f} ({y2}) per 25."
    return out


def ledger_readings(tid: str) -> dict:
    rec = M.topic(tid)
    tel = rec.get("telemetry")
    spq = B.seconds_per_question()
    syl = B.era_note(rec)
    syl = syl[0].upper() + syl[1:]
    if spq:
        syl += f". 2026 Tier-I: 15 minutes per section, {spq:.0f} seconds a question."
    if tel:
        clus = (f"Appeared in {tel['sittings_present']} of {tel['n_sittings']} sittings, {tel['slots_per_25']:.2f} per 25 "
                f"(90% interval {tel['ci90'][0]:.2f} to {tel['ci90'][1]:.2f}); {BAND_PHRASE.get(tel['band'], tel['band'])}, "
                f"{B.where(tel['position'])}.")
    else:
        clus = "Not observed in the sampled sittings; the gap is in the sample."
    lines = dict(ledger_lines(tid))
    coup = maths(lines.get("coupling", "no coupling measured"))
    coup = coup[0].upper() + coup[1:] + "."
    jt = []
    if rec.get("joints"):
        jt.append("Structural joints in past items: " + "; ".join(
            f"{j['name']} {j['share']:.0%}" for j in sorted(rec["joints"], key=lambda j: -j["share"])
            if j["name"] != "Other") + ".")
    elif rec.get("archetypes"):
        jt.append("Word clusters in past stems: " + "; ".join(f"{F.cluster_words(a['terms'])} ({a['share']:.0%})"
                                                             for a in rec["archetypes"][:3]) + ".")
    by = (tel or {}).get("by_year") or {}
    if len(by) == 2:
        (y1, a), (y2, b) = sorted(by.items())
        if abs(a - b) >= 0.3:
            jt.append(f"Count moved from {a:.2f} ({y1}) to {b:.2f} ({y2}) per 25.")
    if (rec.get("repeat_rate") or 0) > 0:
        jt.append(f"{rec['repeat_rate']:.0%} of its items recurred across sittings.")
    if not jt:
        jt.append("No form data measured; read the joints from the web check.")
    return {"syllabus": syl, "clustering": clus, "coupling": coup, "joints": " ".join(jt)}


def _names(ids, k=4) -> str:
    return ", ".join((M.topic(i) or {}).get("short", i) for i in ids[:k]) or "none recorded"


def ledger_lines(tid: str) -> list[tuple[str, str]]:
    rec = M.topic(tid)
    tel = rec.get("telemetry")
    spq = B.seconds_per_question()
    rows = [("radar", B.radar(rec))]
    syl = B.era_note(rec)
    if spq:
        syl += f"; 2026 Tier-I gives 15 minutes per section ({spq:.0f} seconds a question)"
    rows.append(("syllabus", syl))
    if tel:
        rows.append(("clustering",
                     f"appeared in {tel['sittings_present']} of {tel['n_sittings']} sittings; {tel['slots_per_25']:.2f}/25 "
                     f"[{tel['ci90'][0]:.2f}, {tel['ci90'][1]:.2f}]; {tel['band']} (dispersion {tel['dispersion']:.2f}); "
                     f"{B.where(tel['position'])}"
                     + (f"; when present, about {tel['when_present']:g} at once" if tel["band"] == "block" else "")))
        by = tel.get("by_year") or {}
        if by:
            rows.append(("by year", ", ".join(f"{y}: {v:.2f}/25" for y, v in sorted(by.items()))))
    cp = []
    if rec.get("prerequisites"):
        cp.append(f"builds on {_names(rec['prerequisites'])}")
    if rec.get("unlocks"):
        cp.append(f"unlocks {_names(rec['unlocks'])}")
    trade = [c for c in rec.get("coupling") or [] if c["relation"] == "trade-off"]
    move = [c for c in rec.get("coupling") or [] if c["relation"] != "trade-off"]
    if trade:
        cp.append("traded slots with " + ", ".join(f"{(M.topic(c['topic']) or {}).get('short', c['topic'])} "
                                                   f"(rho {c['rho']})" for c in trade[:2]))
    if move:
        cp.append("moved with " + ", ".join(f"{(M.topic(c['topic']) or {}).get('short', c['topic'])} "
                                            f"(rho {c['rho']})" for c in move[:2]))
    if rec.get("similar"):
        cp.append(f"closest wording: {_names([s['topic'] for s in rec['similar']], 2)}")
    rows.append(("coupling", "; ".join(cp) if cp else "no coupling measured"))
    jt = []
    if rec.get("joints"):
        jt.append("structural joints in past items: " + "; ".join(
            f"{j['name']} {j['share']:.0%} ({j['n']} items)" for j in sorted(rec["joints"], key=lambda j: -j["share"])))
    elif rec.get("archetypes"):
        jt.append("word clusters in past stems (not categories): " + "; ".join(
            f"{F.cluster_words(a['terms'])} ({a['share']:.0%}, {', '.join(map(str, a['years']))})"
            for a in rec["archetypes"][:3]))
    if rec.get("recurring"):
        c = rec["recurring"][0]
        jt.append(f"{rec.get('repeat_rate') or 0:.0%} of items recurred across sittings, "
                  f"e.g. \"{F._clean(c['text'], 90)}\"")
    if rec.get("drift"):
        d = rec["drift"]
        jt.append(f"share {d['share_2011']:.0%} in 2011 vs {d['share_2016_17']:.0%} in 2016-17 (weak: 2011 scans)")
    if rec.get("tier2_2016"):
        jt.append(f"Tier-II 2016 share {rec['tier2_2016']['share']:.0%}")
    rows.append(("joints", "; ".join(jt) if jt else "no form data; read the joints from the by-year shift"))
    if rec["section"] == "qa":
        rows.append(("notation", "the source flattens exponents in stems and options: \"x 2\" means x², \"a 3\" means a³"))
    if rec.get("option_geometry"):
        g = rec["option_geometry"]
        rows.append(("options", f"{g['reading']} (nearest wrong option a median {g['median_nearest_gap']:.0%} "
                                f"from the key)"))
    return rows


# ------------------------------------------------------------------ web check
def web_queries(kind: str, tid: str | None = None, sec: str | None = None) -> list[tuple[str, str]]:
    years = sorted(int(k) for k in M.memory()["exam"]["cycles"] if k.isdigit())
    latest, prev = years[-1], years[-2]
    out = []
    if kind == "topic":
        rec = M.topic(tid)
        name, sec = rec.get("short") or rec["name"], rec["section"]
        sname = SEARCH_SECTION.get(sec, sec)
        out.append((f"SSC CGL {latest} Tier 1 exam analysis {sname} topic wise",
                    "Fresh check row: recent per-shift counts for this topic (coaching analyses, secondary)"))
        out.append((f"SSC CGL {prev} Tier 1 {name} question asked shift",
                    "one dated recent question for the previous-year section, marked memory-based"))
        if sec == "ga":
            out.append((f"{name} facts SSC CGL {latest}",
                        "verify every fact the notes state; prefer government, official or encyclopedic sources"))
    else:
        scope = SEARCH_SECTION.get(sec, "") if sec else ""
        out.append((" ".join(f"SSC CGL {latest} Tier 1 exam analysis {scope} topic wise".split()),
                    f"Fresh check row: what the {prev} and {latest} shifts emphasised (secondary)"))
        out.append((f"SSC CGL {latest} notice site:ssc.gov.in",
                    "official dates, pattern and vacancy changes since this ledger was built"))
    return out


WEB_RULES = ("rules: official (ssc.gov.in) outranks coaching sites; label coaching counts and memory-based questions "
             "\"secondary\"; cite every URL under Sources; never change a recorded key; where the web and the ledger "
             "disagree, show both and say which is measured; no web search available: write \"not run\" in Fresh check.")


def web_block(queries: list[tuple[str, str]]) -> str:
    lines = ["[#] WEB CHECK  (run with your web search; the ledger ends in 2017)"]
    for i, (q, why) in enumerate(queries):
        lines.append(f"    {chr(97 + i)}. \"{q}\"  ->  {why}")
    lines.append("    " + WEB_RULES)
    return "\n".join(lines)


# ------------------------------------------------------------------ briefs
def _assemble(blocks: list[str]) -> str:
    out, n = [], 0
    for b in blocks:
        if b.startswith("[#]"):
            n += 1
            b = f"[{n}]" + b[3:]
        out.append(b)
    return "\n\n".join(out)


def _header(title: str, intent: str, extra: str = "") -> str:
    return (f"TRINITY  |  SSC CGL study engine  |  prepared by Akhileshuvar\n"
            f"Brief: {title}  |  intent: {intent}{extra}")


def _past_block(items: list[dict], sec: str) -> str:
    lines = ["[#] PAST QUESTIONS  (real items, recorded keys)"]
    if not items:
        lines.append("    none stored with a recorded key; use the web check for a dated recent item")
    for i, it in enumerate(items, 1):
        v = F.item_view(it)
        lines.append(f"    Q{i}  ({v['label']})  id {v['id']}")
        lines.append(f"        {v['question']}")
        lines.append("        " + "  ".join(f"{k}) {val}" for k, val in v["options"].items()))
        lines.append(f"        recorded key: {v['recorded_key'] or 'none (solve it and say so)'}")
    return "\n".join(lines)


def _evidence_lines(ev: dict) -> list[str]:
    out = []
    for k, v in ev.items():
        if not v or k in ("option_geometry", "radar"):
            continue
        if k == "real_items":
            for j, it in enumerate(v, 1):
                opts = "  ".join(f"{a}) {b}" for a, b in it["options"].items())
                out.append(f"evidence {j}: {it['question']}  |  {opts}  |  key {it['recorded_key']}  "
                           f"({it['exam']}, id {it['id']})")
        elif k == "recurring_items":
            for c in v:
                out.append(f"recurring: \"{c['text']}\" ({c['times']} sittings, {', '.join(map(str, c['years']))})")
        elif isinstance(v, list):
            flat = [x if isinstance(x, str) else (" / ".join(x["terms"]) + (f" ({x['share']:.0%})" if "share" in x
                    else f" ({', '.join(map(str, x.get('years') or []))})")) for x in v]
            out.append(f"{k.replace('_', ' ')}: " + "; ".join(flat))
        elif isinstance(v, dict):
            out.append(f"{k.replace('_', ' ')}: " + ", ".join(f"{a}: {b}" for a, b in v.items()))
        else:
            out.append(f"{k.replace('_', ' ')}: {v}")
    return out


def _route_block(lat: dict, intent: str) -> str:
    lines = [f"[#] ROUTE  (Fermat: {len(lat['route'])} cells, path length {lat['path_length']}; "
             f"each line says where it goes)"]
    for k, step in enumerate(lat["route"], 1):
        c = tuple(step["cell"])
        lines.append(f"    {k}. [{c[0]},{c[1]}] {step['name']}  ->  {F.PLACEMENT[intent].get(c, 'Channel 1')}")
        lines.append(f"       task: {step['task']}")
        for ln in _evidence_lines(step["evidence"]):
            lines.append("       " + ln)
    lines.append("    torque: " + "; ".join(lat["torque"]))
    return "\n".join(lines)


def topic_brief(tid: str, intent: str, depth: int, n_past: int = 2, n_drill: int = 5, matched: str | None = None,
                also: list[str] | None = None) -> str:
    rec = M.topic(tid)
    tel_tid, note = tid, None
    if rec and not rec.get("telemetry"):
        kids = M.children_with_data(tid)
        if kids:
            note = (f"{rec['short']} has no ledger of its own; its observed parts: "
                    + ", ".join(f"{M.topic(k)['short']} ({k})" for k in kids) + ". The numbers below are the first part's.")
            tel_tid = kids[0]
    trec = M.topic(tel_tid)
    route_intent = intent if intent in F.PLACEMENT else "notes"
    lat = F.lattice(tel_tid, route_intent, depth)
    shown = {it["id"] for step in lat["route"] for it in step["evidence"].get("real_items", [])}
    past = [it for it in F.pick_items(tel_tid, n_past + len(shown) + 2) if it["id"] not in shown][:n_past]
    head = _header(f"{rec['short']} ({tid}), {M.SECTIONS.get(rec['section'], rec['section'])}", intent,
                   f"  |  matched \"{matched}\"" if matched and matched != tid else "")
    led = ["[#] LEDGER  (Channel 2 source: measured on real past papers; retrospective, never a forecast)"]
    if note:
        led.append(f"    note       {note}")
    for k, v in ledger_lines(tel_tid):
        led.append(f"    {k:<10} {v}")
    if also:
        led.append("    also       the query also matched: " + ", ".join(
            f"{(M.topic(a) or {}).get('short', a)} ({a})" for a in also))
    ctx = {"title": rec["short"], "radar": radar_sentence(trec), "section": rec["section"],
           "ledger": ledger_readings(tel_tid)}
    return _assemble([head, "\n".join(led), _route_block(lat, route_intent), _past_block(past, trec["section"]),
                      web_block(web_queries("topic", tel_tid)), render_block(intent, n_drill, ctx)])


def overview_data(section: str | None = None) -> dict:
    mem = M.memory()
    secs = [section] if section in M.SECTIONS else ["gi", "qa", "en", "ga"]
    focus = []
    for s in secs:
        sm = mem["sections"][s]
        swings = sorted((r for r in sm["skeleton"] if (M.topic(r["topic"])["telemetry"]["dispersion"] or 0) >= 0.6
                         and r["slots"] >= 0.3), key=lambda r: -(M.topic(r["topic"])["telemetry"]["dispersion"] or 0))[:3]
        bank = sorted(sm["bank_first"][:4], key=lambda t: -M.topic(t)["telemetry"]["slots_per_25"])
        swings = sorted(swings, key=lambda r: -r["slots"])
        focus.append({"section": M.SECTIONS[s], "code": s, "base": sm["base"],
                      "bank_first": [f"{M.topic(t)['short']} {M.topic(t)['telemetry']['slots_per_25']:.2f}"
                                     for t in bank],
                      "swings": [f"{M.topic(r['topic'])['short']} {r['slots']:.2f} ({r['band']})" for r in swings]})
    traps = []
    for tid, rec in mem["topics"].items():
        tel = rec.get("telemetry")
        if ":" in tid or not tel or rec["section"] not in secs:
            continue
        g = rec.get("option_geometry")
        if g and g["median_nearest_gap"] <= 0.10 and tel["slots_per_25"] >= 0.8:
            traps.append((tel["slots_per_25"], rec["short"], "close options: approximate working picks a planted near-miss",
                          f"nearest wrong option a median {g['median_nearest_gap']:.0%} from the key, {g['n']} items"))
        if (rec.get("repeat_rate") or 0) >= 0.3:
            traps.append((tel["slots_per_25"], rec["short"], "recurring material: the setter reused items",
                          f"{rec['repeat_rate']:.0%} of items recurred across sittings"))
        if tel["band"] == "block":
            traps.append((tel["slots_per_25"] + 3, rec["short"], "all-or-nothing block: about 5 questions on one passage",
                          f"present in {tel['sittings_present']} of {tel['n_sittings']} sittings, "
                          f"{tel['when_present']:.2f} when present"))
    merged: dict = {}
    for w, name, trap, ev in traps:
        m = merged.setdefault(name, [w, [], []])
        m[0] = max(m[0], w)
        m[1].append(trap)
        m[2].append(ev)
    traps = sorted(((m[0], name, "; ".join(m[1]), "; ".join(m[2])) for name, m in merged.items()), key=lambda x: -x[0])
    shifts = []
    for tid, rec in mem["topics"].items():
        by = (rec.get("telemetry") or {}).get("by_year") or {}
        if ":" in tid or len(by) != 2 or rec["section"] not in secs:
            continue
        a, b = by.get("2016", 0), by.get("2017", 0)
        if abs(a - b) >= 0.9:
            shifts.append((abs(a - b), f"{rec['short']} {a:.2f} to {b:.2f}"))
    shifts.sort(reverse=True)
    pairs, seen = [], set()
    for tid, rec in mem["topics"].items():
        if rec["section"] not in secs:
            continue
        for c in rec.get("coupling") or []:
            key = tuple(sorted((tid, c["topic"])))
            if key in seen or c["relation"] != "trade-off":
                continue
            seen.add(key)
            pairs.append((abs(c["rho"]), f"{rec['short']} vs {M.topic(c['topic'])['short']} (rho {c['rho']})"))
    pairs.sort(reverse=True)
    return {"focus": focus, "traps": [{"topic": t[1], "trap": t[2], "evidence": t[3]} for t in traps[:7]],
            "template_shifts_2016_to_2017": [s[1] for s in shifts[:6]],
            "slot_trades_2016": [p[1] for p in pairs[:4]], "guess_ev": mem["exam"]["guess_ev"]}


def _exam_facts_line() -> str:
    p = ((M.memory()["exam"]["cycles"].get("2026") or {}).get("pattern") or {}).get("tier_1") or {}
    spq = B.seconds_per_question()
    return (f"CGL 2026 Tier-I: {p.get('questions')} questions, {p.get('marks')} marks, {p.get('duration_minutes')} minutes, "
            f"{p.get('sectional_timing')}, {p.get('negative_marking')} deducted per wrong answer "
            f"({spq:.0f} seconds a question).")


def _vacancy_line() -> str:
    v = (M.memory()["exam"]["cycles"].get("2026") or {}).get("vacancies") or {}
    if not v.get("figure"):
        return "not stored"
    return (f"CGL 2026: {v['figure']:,} tentative vacancies as on {v.get('as_on')} (official revision; the notice's "
            f"earlier figure was about 12,256)")


SYLLABUS_ARC = ("Revised format from CGL 2010; computer-based from 2016; two tiers from 2022; sectional timers and "
                "Paper-III restored in 2026. No Tier-I topic was removed in any recorded notice.")
JOINTS_ARC = ("Variation has entered through the English passage type (comprehension in 2016, cloze in 2017), the "
              "share of advanced maths in Quant (algebra and trigonometry up in 2017) and figure items in Reasoning.")


def _overview_ctx(section: str | None = None) -> dict:
    od = overview_data(section)
    focus_rows = [(f["section"], "; ".join(f["bank_first"]), "; ".join(f["swings"]) or "none measured")
                  for f in od["focus"]]
    trap_rows = [(t["topic"], t["trap"][0].upper() + t["trap"][1:], t["evidence"][0].upper() + t["evidence"][1:])
                 for t in od["traps"]]
    base = "; ".join(f"{SECTION_SHORT[f['code']]} {f['base'].replace('CGL ', '').replace(' Tier-I', '')}"
                     for f in od["focus"])
    return {"what": f"A map of the Tier-I paper measured on real past sittings ({base}).",
            "focus_rows": focus_rows, "trap_rows": trap_rows,
            "ledger": {"syllabus": SYLLABUS_ARC,
                       "shifts": "2016 to 2017, per 25: " + "; ".join(od["template_shifts_2016_to_2017"]) + ".",
                       "coupling": maths("Slot trades inside 2016 sittings: " + "; ".join(od["slot_trades_2016"]) + "."),
                       "joints": JOINTS_ARC}}


def _overview_ledger() -> str:
    ge = M.memory()["exam"]["guess_ev"]
    return "\n".join([
        "[#] LEDGER  (measured on real past papers; retrospective, never a forecast; the tables in RENDER are pre-filled from it)",
        f"    pattern    {_exam_facts_line()}",
        f"    vacancies  {_vacancy_line()}",
        f"    marking    blind guess {ge['blind_guess_ev']:+.3f}, one option out {ge['one_option_eliminated_ev']:+.3f}, "
        f"two out {ge['two_options_eliminated_ev']:+.3f} expected marks per attempt",
        "    tap        any topic directly: fourier_brief with an id from trinity://topics"])


def overview_brief(section: str | None = None) -> str:
    title = M.SECTIONS[section] if section in M.SECTIONS else "whole exam"
    return _assemble([_header(title, "overview"), _overview_ledger(), web_block(web_queries("exam", sec=section)),
                      render_block("overview", ctx=_overview_ctx(section))])


def plan_brief(weeks: str = "8", hours: str = "4") -> str:
    mem = M.memory()
    spq = B.seconds_per_question() or 36
    bank_rows, budget_rows = [], []
    for sec in ("gi", "qa", "en", "ga"):
        sm = mem["sections"][sec]
        tot = 0.0
        for t in sm["bank_first"][:4]:
            tel = M.topic(t)["telemetry"]
            tot += tel["slots_per_25"]
            bank_rows.append((SECTION_SHORT[sec], M.topic(t)["short"], f"{tel['slots_per_25']:.2f}",
                              PATTERN_LABEL.get(tel["band"], tel["band"])))
        budget_rows.append((SECTION_SHORT[sec], f"{spq:.0f}", f"{tot * spq:.0f}"))
    ge = mem["exam"]["guess_ev"]
    marking_rows = [("Blind guess", f"{ge['blind_guess_ev']:+.3f}"),
                    ("One option eliminated", f"{ge['one_option_eliminated_ev']:+.3f}"),
                    ("Two options eliminated", f"{ge['two_options_eliminated_ev']:+.3f}")]
    oc = _overview_ctx()
    ctx = {"facts": _exam_facts_line(), "bank_rows": bank_rows, "budget_rows": budget_rows,
           "marking_rows": marking_rows, "ledger": oc["ledger"]}
    return _assemble([_header(f"study plan, {weeks} weeks at {hours} hours a day", "plan"), _overview_ledger(),
                      web_block(web_queries("exam")), render_block("plan", ctx=ctx)])


def brief(query: str, intent: str = "notes", depth: int = 3, n_drill: int = 5) -> str:
    intent = intent if intent in INTENTS else "notes"
    r = M.resolve(query)
    if r.kind == "topic":
        return topic_brief(r.id, intent, depth, n_drill=n_drill, matched=r.matched, also=r.also)
    if r.kind == "section":
        return plan_brief() if intent == "plan" else overview_brief(r.id)
    if r.kind == "exam":
        return plan_brief() if intent == "plan" else overview_brief()
    names = ", ".join(f"{(M.topic(t) or {}).get('short', t)} ({t})" for t in r.also) or "none"
    return (f"TRINITY  |  no SSC CGL topic matched \"{query}\". Closest: {names}. Call fourier_brief with one of these "
            "ids, a section (reasoning, quant, english, general awareness), or call exam_overview.")
