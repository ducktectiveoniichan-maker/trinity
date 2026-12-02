"""Fermat (Kars): routes the answer through a 3x3 lattice of angles.

    S = {(x, y) in Z^2 | -1 <= x <= 1, -1 <= y <= 1}      (a Moore neighbourhood)

    x: -1 the paper setter's view    0 the topic itself    +1 another topic or discipline
    y: -1 failure (how marks are lost)   0 the baseline   +1 the next step

Kars is light, and Fermat's principle says light takes the path of least time.
So Fermat never fills all nine cells. Bernoulli's telemetry applies torque to
each cell's weight, the top `depth` cells are kept, and they are visited along
the shortest Manhattan path from the centre. Fewer cells for a small model,
more for a large one: the route stays deterministic and explainable."""
from __future__ import annotations

from . import memory as M

CELLS = {
    (0, 0): ("Core premise",
             "State the idea cleanly: the definition, the one rule or formula that carries most of these questions, "
             "and the form the question takes in this paper."),
    (0, -1): ("Usual mistake",
              "Name the most common way candidates lose this mark and the 5-second check that prevents it."),
    (-1, -1): ("Setter's traps",
               "Use the real options in the evidence: say which slip each wrong option rewards (wrong base, unit, "
               "partial step, sign, look-alike word) and how to spot it before computing."),
    (1, -1): ("Cross-topic break",
              "Show where a neighbouring topic breaks the usual method here, using the prerequisite or partner listed."),
    (-1, 0): ("Why the setter asks it",
              "Explain what this item tests from the setter's side, using Bernoulli's slot, position and repeat numbers."),
    (1, 0): ("Lateral analogy",
             "Map the structure onto a topic or everyday system the candidate already owns (see evidence)."),
    (-1, 1): ("Setter's rotation",
              "Show the variants the setter rotates through (archetypes and year shifts in evidence) and how to "
              "recognise each from its first line."),
    (0, 1): ("Harder version",
             "Give the next step up: the same idea with one more layer, as a worked mini-example."),
    (1, 1): ("Borrowed shortcut",
             "Give a shortcut borrowed from another topic that cuts time per question, shown on one example."),
}

INTENT_BASE = {
    "notes": {(0, 0): 1.0, (0, -1): .8, (-1, -1): .7, (1, 1): .6, (-1, 0): .5, (1, 0): .4, (0, 1): .4,
              (-1, 1): .3, (1, -1): .3},
    "drill": {(-1, -1): 1.0, (0, -1): .9, (0, 1): .8, (-1, 1): .6, (0, 0): .4, (1, 1): .4, (1, -1): .3,
              (-1, 0): .2, (1, 0): .2},
    "revise": {(0, 0): 1.0, (-1, 0): .7, (0, -1): .7, (1, 1): .5, (-1, -1): .5, (-1, 1): .4, (0, 1): .3,
               (1, 0): .3, (1, -1): .2},
    "doubt": {(0, 0): 1.0, (0, -1): .6, (1, 0): .5, (-1, -1): .4, (1, 1): .3, (0, 1): .3, (-1, 0): .2,
              (-1, 1): .2, (1, -1): .2},
}
INTENT_BASE["plan"] = INTENT_BASE["revise"]
FORCED = {"notes": (0, 0), "revise": (0, 0), "doubt": (0, 0)}

# Where each cell lands in the rendered output, per intent. The skeleton never changes; the route decides
# what goes inside it.
PLACEMENT = {
    "notes": {(0, 0): "section 1, Core idea", (1, 0): "section 1, Core idea (the analogy line)",
              (0, -1): "section 4, Traps", (-1, -1): "section 4, Traps", (1, -1): "section 4, Traps",
              (1, 1): "section 3, Method (the Shortcut line)", (0, 1): "section 3, Method (the Next level line)",
              (-1, 0): "Ledger, Clustering row and commentary", (-1, 1): "Ledger, Joints row"},
    "revise": {(0, 0): "section 1, Rules", (1, 0): "section 1, Rules", (1, 1): "section 1, Rules (a shortcut row)",
               (0, -1): "section 2, Traps", (-1, -1): "section 2, Traps", (1, -1): "section 2, Traps",
               (0, 1): "section 3, the solution", (-1, 0): "Ledger commentary", (-1, 1): "Ledger commentary"},
    "drill": {(0, 0): "section 1, the first practice items", (1, 0): "section 1, one item in disguised form",
              (0, -1): "section 2, the trap column", (-1, -1): "section 1 distractors and section 2 trap column",
              (1, -1): "section 1, one cross-topic item", (1, 1): "section 2, the working column",
              (0, 1): "section 1, the last practice items", (-1, 0): "Ledger commentary",
              (-1, 1): "section 1, one rotated form, and the Ledger Joints row"},
    "doubt": {(0, 0): "section 1, Answer", (1, 0): "section 2, Why it works", (1, 1): "section 2, Why it works",
              (0, -1): "section 3, Trap to watch", (-1, -1): "section 3, Trap to watch",
              (1, -1): "section 3, Trap to watch", (0, 1): "section 4, the solution", (-1, 0): "Ledger commentary",
              (-1, 1): "Ledger commentary"},
}


def cluster_words(terms: list[str], k: int = 3) -> str:
    """NMF terms come as overlapping unigrams and bigrams; keep the first k distinct words."""
    seen: list[str] = []
    for t in terms:
        for w in t.split():
            if w not in seen:
                seen.append(w)
    return ", ".join(seen[:k])


def torque(rec: dict) -> tuple[dict, list[str]]:
    adj: dict = {c: 0.0 for c in CELLS}
    why: list[str] = []
    if rec.get("section") == "ga":
        adj[(1, 1)] -= .4
        adj[(0, 1)] -= .2
        adj[(1, 0)] += .2
        adj[(-1, 0)] += .2
        why.append("facts topic: anchors and look-alike options matter more than shortcuts")
    elif rec.get("section") == "en":
        adj[(1, 1)] -= .2
        why.append("language topic: the rule and its common wrong form matter more than shortcuts")
    tel = rec.get("telemetry")
    if not tel:
        adj[(-1, 1)] += .3
        why.append("unobserved in the sample: lean on the setter's rotation and say plainly what the data cannot see")
    else:
        if tel["band"] == "fixed-slot" and tel["presence"] >= 0.7:
            adj[(0, -1)] += .3
            adj[(-1, -1)] += .3
            why.append("fixed slot: the template barely moves, so precision on the known form pays")
        if tel["band"] in ("lottery", "block"):
            for c in ((1, 0), (1, 1), (-1, 1)):
                adj[c] += .3
            why.append(f"{tel['band']}: the count swings, so breadth and recognition matter more than one drilled form")
        by = tel.get("by_year") or {}
        if len(by) == 2 and abs(list(by.values())[0] - list(by.values())[1]) >= 0.75:
            adj[(-1, 1)] += .2
            why.append("its count moved between 2016 and 2017: the setter rotates it")
    if (rec.get("repeat_rate") or 0) >= 0.15:
        adj[(-1, 0)] += .3
        why.append(f"{rec['repeat_rate']:.0%} of its items recur across sittings: the setter reuses material")
    if rec.get("prerequisites"):
        adj[(1, -1)] += .2
        why.append("has prerequisites: a weak base topic breaks this one")
    if rec.get("coupling"):
        adj[(-1, 1)] += .2
        rels = {c["relation"] for c in rec["coupling"]}
        why.append("trades slots with another topic inside the section" if "trade-off" in rels
                   else "moves with another topic inside the section")
    g = rec.get("option_geometry")
    if g:
        if g["median_nearest_gap"] <= 0.10:
            adj[(-1, -1)] += .3
            why.append("tight options: the nearest wrong option sits within 10% of the key, so traps decide marks")
        elif g["median_nearest_gap"] >= 0.25:
            adj[(1, 1)] += .2
            why.append("loose options: estimation separates the key, so a shortcut beats full working")
    return adj, why


def _route(cells: list[tuple[int, int]], score: dict) -> list[tuple[int, int]]:
    start = (0, 0) if (0, 0) in cells else min(cells, key=lambda c: (abs(c[0]) + abs(c[1]), -score[c]))
    path, left = [start], [c for c in cells if c != start]
    while left:
        cur = path[-1]
        nxt = min(left, key=lambda c: (abs(c[0] - cur[0]) + abs(c[1] - cur[1]), -score[c]))
        path.append(nxt)
        left.remove(nxt)
    return path


def _clean(text: str, limit: int = 260) -> str:
    import re
    t = re.sub(r"[\u200b\u200c\u200d\u2060\ufeff]", "", text or "")   # zero-width marks from the source pages
    t = " ".join(t.split())
    t = re.sub(r"What you will get:.*$", "", t)
    if len(re.sub(r"[ऀ-ॿ]", "", t)) > 30:
        t = re.sub(r"[ऀ-ॿ][ऀ-ॿ\s,.?;:'\"()-]*", " ", t)
    t = " ".join(t.split())
    return t if len(t) <= limit else t[: limit - 3] + "..."


def pick_items(tid: str, n: int = 2, numeric_first: bool = False, skip: int = 0, year: int | None = None,
               answered_only: bool = True) -> list[dict]:
    pool = M.items_by_topic().get(tid, [])
    if not pool and ":" not in tid:
        for k in M.children_with_data(tid):
            pool = pool + M.items_by_topic().get(k, [])
    def ok(it):
        key, opts = it.get("correct_answer"), it.get("options")
        if key and isinstance(opts, dict) and key not in opts:
            return False                    # a recorded key that names no option is a source error: never show it
        if answered_only and not key:
            return False
        if year and it.get("year") != year:
            return False
        o = it.get("options")
        return isinstance(o, dict) and len(o) >= 4 and not it.get("has_figure") and len(it.get("question_text") or "") > 25
    pool = [it for it in pool if ok(it)]
    def rank(it):
        numeric = sum(ch.isdigit() for ch in str(it.get("options")))
        return (-(it.get("year") or 0) if not numeric_first else -numeric, it["id"])
    pool.sort(key=rank)
    seen, out = set(), []
    for it in pool:
        key = (it.get("paper_id"), _clean(it["question_text"], 60))
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out[skip: skip + n]


TIER = {"tier-1": "Tier-I", "tier-2": "Tier-II", "tier-3": "Tier-III"}


def when(it: dict) -> str:
    """One label format for every item: CGL 2016 Tier-I, 8 Sep 2016, evening shift."""
    import datetime as _dt
    parts = [f"CGL {it.get('year')} {TIER.get(it.get('tier'), it.get('tier') or '')}".strip()]
    if it.get("date"):
        try:
            d = _dt.date.fromisoformat(it["date"])
            parts.append(f"{d.day} {d.strftime('%b %Y')}")
        except ValueError:
            parts.append(it["date"])
    shift = str(it.get("shift") or "").replace("-", " ")
    if shift and shift != "None":
        parts.append(shift if "shift" in shift or "sitting" in shift else f"{shift} shift")
    return ", ".join(parts)


def item_view(it: dict) -> dict:
    return {
        "id": it["id"], "exam": f"CGL {it.get('year')} {TIER.get(it.get('tier'), it.get('tier'))}",
        "label": when(it), "date": it.get("date"), "question": _clean(it["question_text"], 700),
        "options": {k: _clean(str(v), 90) for k, v in (it.get("options") or {}).items()},
        "recorded_key": it.get("correct_answer"), "key_source": it.get("answer_source"),
        "source_url": it.get("source_url"),
    }


def _names(ids) -> list[str]:
    return [(M.topic(i) or {}).get("short") or (M.topic(i) or {}).get("name", i) for i in ids]


def evidence(cell: tuple[int, int], tid: str, rec: dict) -> dict:
    tel = rec.get("telemetry") or {}
    if cell == (-1, -1):
        ev = {"real_items": [item_view(i) for i in pick_items(tid, 2, numeric_first=True)]}
        if rec.get("option_geometry"):
            ev["option_geometry"] = rec["option_geometry"]["reading"]
        return ev
    if cell == (0, -1):
        return {"option_geometry": rec["option_geometry"]["reading"]} if rec.get("option_geometry") else {}
    if cell == (1, -1):
        return {"prerequisites": _names(rec.get("prerequisites") or []),
                "slot_partners": [f"{(M.topic(c['topic']) or {}).get('name', c['topic'])} ({c['relation']}, "
                                  f"rho {c['rho']})" for c in rec.get("coupling") or []][:3]}
    if cell == (-1, 0):
        ev = {"radar": rec.get("forensic_line")}
        if rec.get("recurring"):
            ev["recurring_items"] = [{"text": _clean(c["text"], 160), "times": c["times"], "years": c["years"]}
                                     for c in rec["recurring"][:2]]
        return ev
    if cell == (0, 0):     # Channel 1 evidence: subthemes only, never ledger numbers
        if rec.get("joints"):
            return {"subthemes_in_past_items": [j["name"] for j in sorted(rec["joints"], key=lambda j: -j["share"])
                                                if j["name"] != "Other"]}
        return {"word_clusters_in_past_stems": [cluster_words(a["terms"]) for a in rec.get("archetypes") or []][:4]}
    if cell == (1, 0):
        return {"similar_topics": _names([s["topic"] for s in rec.get("similar") or []][:3])}
    if cell == (-1, 1):
        ev = {"by_year": tel.get("by_year")}
        if rec.get("joints"):
            ev["structural_joints"] = [f"{j['name']} {j['share']:.0%}" for j in rec["joints"] if j["name"] != "Other"]
        else:
            ev["word_clusters_by_year"] = [f"{cluster_words(a['terms'])} ({', '.join(map(str, a['years']))})"
                                           for a in rec.get("archetypes") or []][:4]
        if rec.get("drift"):
            d = rec["drift"]
            ev["drift"] = f"share {d['share_2011']:.0%} in 2011 vs {d['share_2016_17']:.0%} in 2016-17 ({d['quality']})"
        trade = [c for c in rec.get("coupling") or [] if c["relation"] == "trade-off"]
        if trade:
            ev["swaps_with"] = _names([c["topic"] for c in trade])
        return ev
    if cell == (0, 1):
        ev = {"unlocks": _names(rec.get("unlocks") or [])}
        if rec.get("tier2_2016"):
            ev["tier2_share_2016"] = rec["tier2_2016"]["share"]
        return ev
    if cell == (1, 1):
        return {"borrow_from": _names([s["topic"] for s in rec.get("similar") or []][:2] + (rec.get("prerequisites") or [])[:1])}
    return {}


def lattice(tid: str, intent: str = "notes", depth: int = 3) -> dict:
    rec = M.topic(tid)
    if rec is None:
        return {"error": f"unknown topic id {tid!r}"}
    depth = max(1, min(9, int(depth)))
    base = INTENT_BASE.get(intent, INTENT_BASE["notes"])
    adj, why = torque(rec)
    score = {c: round(base[c] + adj[c], 2) for c in CELLS}
    ranked = sorted(CELLS, key=lambda c: -score[c])
    chosen = ranked[:depth]
    forced = FORCED.get(intent)
    if forced and forced not in chosen:
        chosen = [forced] + chosen[: depth - 1]
    path = _route(chosen, score)
    steps = [abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(path, path[1:])]
    return {
        "topic": tid, "intent": intent, "depth": depth,
        "route": [{"cell": list(c), "name": CELLS[c][0], "task": CELLS[c][1], "weight": score[c],
                   "evidence": evidence(c, tid, rec)} for c in path],
        "path_length": sum(steps),
        "torque": why or ["no telemetry torque: intent weights alone"],
        "skipped": [{"cell": list(c), "name": CELLS[c][0], "weight": score[c]} for c in ranked if c not in path],
    }
