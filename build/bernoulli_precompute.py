"""Bernoulli precompute: the offline half of Trinity.

Reads the SSC CGL dataset under data/, relabels what the source tagger got
wrong, measures the exam's topology from real past sittings, and writes the
static memory the MCP server serves at runtime:

    src/trinity/data/memory.json      telemetry, archetypes, coupling, exam facts
    src/trinity/data/items.jsonl.gz   every real question, relabelled
    docs/AUDIT.md                     what was relabelled and why

Everything here is retrospective. Nothing in this file predicts a future paper.

Run:  python build/bernoulli_precompute.py      (needs numpy + scikit-learn)
"""
from __future__ import annotations

import collections as C
import datetime as dt
import gzip
import json
import math
import re
from pathlib import Path

import numpy as np
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "ssc-cgl-linked" / "llm"
ANN = ROOT / "data" / "annotations"
OUT = ROOT / "src" / "trinity" / "data"
DOCS = ROOT / "docs"
RNG = np.random.default_rng(1729)

# --------------------------------------------------------------------------
# 0. load
# --------------------------------------------------------------------------
Q = [json.loads(l) for l in open(SRC / "questions.jsonl", encoding="utf-8")]
SYL = json.load(open(SRC / "syllabus.json", encoding="utf-8"))
DEP = json.load(open(SRC / "topic_dependencies.json", encoding="utf-8"))["edges"]
META = [json.loads(l) for l in open(SRC / "exam_meta.jsonl", encoding="utf-8")]
EVENTS = [json.loads(l) for l in open(SRC / "events.jsonl", encoding="utf-8")]

TOPIC = {t["id"]: t for t in SYL["topics"]}
# Topics Trinity adds because real GA items need a home the syllabus lacks.
TOPIC.setdefault("ga.static_gk", {
    "id": "ga.static_gk", "name": "Static GK (books, firsts, HQs, national symbols, days)",
    "section": "ga", "official_labels": [], "first_listed": None,
    "notes": "Added by Trinity: not an official heading. Holds static facts that recur in GA.",
})

SHORT = {  # display names for notes and search queries; official labels stay in the ledger
    "ck.computer_basics": "Computer basics", "en.antonyms": "Antonyms", "en.cloze": "Cloze test",
    "en.comprehension": "Reading comprehension", "en.correct_english": "Correct English", "en.error_spotting": "Error spotting",
    "en.fill_blanks": "Fill in the blanks", "en.idioms_phrases": "Idioms and phrases", "en.narration": "Narration",
    "en.one_word_substitution": "One-word substitution", "en.para_jumbles": "Para jumbles",
    "en.sentence_improvement": "Sentence improvement", "en.spellings": "Spellings", "en.synonyms": "Synonyms",
    "en.voice": "Active and passive voice", "en.vocabulary": "Vocabulary", "en.grammar": "Grammar",
    "ga.culture": "Art and culture", "ga.current_events": "Current affairs", "ga.economy": "Economy",
    "ga.environment_society": "Environment", "ga.environment_society:environment": "Environment",
    "ga.everyday_science": "General science", "ga.everyday_science:biology": "Biology",
    "ga.everyday_science:chemistry": "Chemistry", "ga.everyday_science:physics": "Physics",
    "ga.general_policy": "Government schemes", "ga.geography": "Geography", "ga.history": "History",
    "ga.history:ancient": "Ancient history", "ga.history:medieval": "Medieval history", "ga.history:modern": "Modern history",
    "ga.neighbouring_countries": "Neighbouring countries", "ga.polity": "Polity", "ga.scientific_research": "Science and technology",
    "ga.sports": "Sports", "ga.static_gk": "Static GK", "gi.analogy": "Analogy", "gi.analysis": "Order and seating",
    "gi.arithmetical_reasoning": "Ranking, ages and calendar", "gi.classification": "Classification",
    "gi.coding_decoding": "Coding-decoding", "gi.embedded_figures": "Embedded figures", "gi.numerical_operations": "Missing number",
    "gi.observation": "Figure counting", "gi.pattern_completion": "Pattern completion", "gi.pattern_folding": "Paper folding",
    "gi.problem_solving": "Problem solving", "gi.relationship_concepts": "Blood relations", "gi.series": "Series",
    "gi.series.number": "Number series", "gi.series.semantic": "Word order and letter-gap series",
    "gi.space_orientation": "Direction sense", "gi.space_visualization": "Mirror images, cubes and dice",
    "gi.statement_conclusion": "Statement and conclusion", "gi.syllogism": "Syllogism",
    "gi.symbolic_operations": "Mathematical operations", "gi.venn_diagrams": "Venn diagrams", "gi.word_building": "Word building",
    "qa.algebra.identities": "Algebra", "qa.averages": "Averages", "qa.data.pie_chart": "Pie charts",
    "qa.data.tables_graphs": "Data interpretation", "qa.discount": "Discount", "qa.geometry.circle": "Circles",
    "qa.geometry.quadrilaterals": "Quadrilaterals", "qa.geometry.triangle_centres": "Triangles", "qa.interest": "Interest",
    "qa.interest.compound": "Compound interest", "qa.interest.simple": "Simple interest", "qa.mensuration": "Mensuration",
    "qa.mixture_alligation": "Mixture and alligation", "qa.number_system": "Number system", "qa.percentage": "Percentage",
    "qa.profit_loss": "Profit and loss", "qa.ratio_proportion": "Ratio and proportion", "qa.square_roots": "Simplification",
    "qa.time_distance": "Time and distance", "qa.time_work": "Time and work", "qa.trig.heights_distances": "Heights and distances",
    "qa.trig.ratios": "Trigonometry", "qa.trig.standard_identities": "Trigonometric identities",
    "qa.simple_probability": "Probability", "qa.central_tendency": "Mean, median and mode", "qa.partnership": "Partnership",
}

SECTION_NAME = {"gi": "General Intelligence & Reasoning", "ga": "General Awareness",
                "qa": "Quantitative Aptitude", "en": "English Comprehension",
                "ck": "Computer Knowledge", "st": "Statistics", "fe": "Finance & Economics",
                "wr": "Descriptive writing"}


def method_of(x):
    return x.get("tag_method") or (x.get("topic_assignment") or {}).get("method")


# --------------------------------------------------------------------------
# 1. relabel
# --------------------------------------------------------------------------
annotations = {}
for p in sorted(ANN.glob("*.jsonl")):
    for l in open(p, encoding="utf-8"):
        a = json.loads(l)
        annotations[a["id"]] = a

GI_RULES = [  # first match wins
    (r"sequentially placed at the gaps|letter series", "gi.series", "letter_gap"),
    (r"matri(x|ces)", "gi.coding_decoding", "matrix"),
    (r"\b\d+(st|nd|rd|th) (from|position from) (the )?(left|right|top|bottom)|\branks?\b.*\b(from|in)\b", "gi.arithmetical_reasoning", "ranking"),
    (r"odd (word|one|number|letter|pair)|does not belong|different from the rest", "gi.classification", None),
    (r"cannot be formed|can be formed|using the letters of the given word", "gi.word_building", None),
    (r"series|next term|missing term|complete the series|wrong (number|term)", "gi.series", None),
    (r"\bcoded?\b|code language|coding", "gi.coding_decoding", None),
    (r"how many (triangles|squares|rectangles|lines|circles)|number of (triangles|squares|rectangles)",
     "gi.observation", "figure_counting"),
    (r"mirror|water image", "gi.space_visualization", "mirror_water_image"),
    (r"folded|unfold|paper is (folded|cut)|punched", "gi.pattern_folding", None),
    (r"\bcube\b|\bdice\b|\bdie\b", "gi.space_visualization", "cube_dice"),
    (r"venn|represents? the (relation|relationship)|diagram (best )?represents", "gi.venn_diagrams", None),
    (r"statement|conclusion|assumption", "gi.statement_conclusion", None),
    (r"dictionary|logical (order|sequence)|meaningful (order|sequence)", "gi.series.semantic", "word_order"),
    (r"\bages?\b|years (old|ago|hence)|older|younger", "gi.arithmetical_reasoning", "ages"),
    (r"calendar|day of the week|which day|birthday", "gi.arithmetical_reasoning", "calendar"),
    (r"facing|\bnorth\b|\bsouth\b|\beast\b|\bwest\b|direction", "gi.space_orientation", None),
    (r"brother|sister|father|mother|\bson\b|daughter|uncle|aunt|nephew|niece|husband|wife|grand",
     "gi.relationship_concepts", "blood_relations"),
    (r"embedded|hidden in", "gi.embedded_figures", None),
    (r"interchang|denotes|stands for|mathematical (operation|sign)|balance the (equation|given)",
     "gi.symbolic_operations", None),
    (r"missing number|replace the question mark|which number will replace", "gi.numerical_operations", None),
    (r"answer figure|complete the pattern", "gi.pattern_completion", None),
    (r"related (word|letter|number|pair)|::|\bis to\b", "gi.analogy", None),
]

EN_RULES = [  # the instruction text travels with each English item, so these apply to all of them
    (r"idiom", "en.idioms_phrases"),
    (r"substituted for the given word|one word substitut|single word for", "en.one_word_substitution"),
    (r"words have been left out|cloze", "en.cloze"),
    (r"passage is given|read the passage|questions following it|following passage", "en.comprehension"),
    (r"\bspelt\b|spelling|mis-?spelt", "en.spellings"),
    (r"opposite in meaning|opposite of|antonym", "en.antonyms"),
    (r"similar in meaning|same meaning|nearest in meaning|synonym", "en.synonyms"),
    (r"active voice|passive voice|\bvoice\b", "en.voice"),
    (r"direct speech|indirect speech|narration|reported speech", "en.narration"),
    (r"labelled sentences|rearrange|jumbled|proper sequence|logical sequence", "en.para_jumbles"),
    (r"\berrors?\b", "en.error_spotting"),
    (r"improve|improvement|underlined|\bbold\b|italici[sz]ed", "en.sentence_improvement"),
    (r"blank|_{3,}|\bfill\b", "en.fill_blanks"),
]

GI_TRUSTED = {"gi.syllogism", "gi.series.number", "gi.word_building", "gi.space_orientation",
              "gi.statement_conclusion"}

TRIG = (r"θ|(?<![a-z])(sin|cos|tan|cot|cosec)\s*\d*\s*([θabxyαβ(]|\d+\s*°)|(?<![a-z])(sin|cos|tan|cot|cosec)(?![a-z])"
        r"|(?<!\d )(?<!\d)\bsec\s*\d*\s*([θabxyαβ(]|\d+\s*°)")   # "48 sec" is seconds, "cost" is not cos
QA_RULES = [  # keyword tags in Quant mistook DI, geometry and trig for the words they contain
    (r"\bl\.?c\.?m\b|\bh\.?c\.?f\b|\bbeeps?\b|bells? (toll|ring)|(toll|ring|beep)\w* together", "qa.number_system"),
    (r"pie[- ]?chart|bar (graph|chart|diagram)|line graph|histogram|the (following )?(table|graph|chart)|"
     r"given (table|graph|chart)|study the (table|graph|chart)", "qa.data.tables_graphs"),
    (r"angle of elevation|angle of depression|height of the (tower|pole|building)", "qa.trig.heights_distances"),
    (TRIG, "qa.trig.ratios"),
    (r"\bvolume\b|surface area|cylinder|\bcone\b|sphere|hemisphere|\bcuboid\b|\bprism\b|pyramid", "qa.mensuration"),
    (r"\bcircle\b|\bradius\b|\bchord\b|\btangent\b|\bdiameter\b|circumference|semicircle", "qa.geometry.circle"),
    (r"triangle|∆|\bmedians?\b|centroid|orthocent|incent|circumcent|isosceles|equilateral", "qa.geometry.triangle_centres"),
    (r"rhombus|parallelogram|trapezium|quadrilateral", "qa.geometry.quadrilaterals"),
]

JUNK = re.compile(r"^\s*description:\s*http|^\(?[a-d]\)?\s*\d+\.\s*\(|^\(\d\)\s*\d+\.", re.I)


def first_match(rules, text):
    t = text.lower()
    for rule in rules:
        if re.search(rule[0], t):
            return rule
    return None


relabel_log = C.Counter()
items = []
for x in Q:
    x = dict(x)
    orig = x.get("topic_id")
    m = method_of(x)
    text = x.get("question_text") or ""
    facet, excluded, how, conf = None, False, "source_tag", (x.get("tag_confidence")
                                                              or (x.get("topic_assignment") or {}).get("confidence"))
    a = annotations.get(x["id"])
    if a is not None:
        how, conf, facet = "llm_annotation", "high", a.get("facet")
        if a.get("topic_id") is None:
            excluded = True
        else:
            x["topic_id"] = a["topic_id"]
        if a.get("note") and "two-column" in a["note"] and not excluded:
            conf = "low"
    elif x["section"] == "en":
        r = first_match(EN_RULES, text)
        if r:
            x["topic_id"], how = r[1], "instruction_rule"
            conf = "high" if x["year"] in (2016, 2017) else "low"
    elif x["section"] == "gi" and not (m == "instruction_pattern" and orig in GI_TRUSTED):
        r = first_match(GI_RULES, text)
        if r:
            x["topic_id"], facet, how, conf = r[1], r[2], "pattern_rule", "medium"
    elif x["section"] == "qa" and m == "keyword_section":
        r = first_match(QA_RULES, text)
        if r and not (r[1] == "qa.data.tables_graphs" and (orig or "").startswith("qa.data.")) \
                and not (orig or "").startswith(r[1]):
            x["topic_id"], how, conf = r[1], "pattern_rule", "medium"
    key, opts = x.get("correct_answer"), x.get("options")
    if key and isinstance(opts, dict) and key not in opts:
        norm = lambda v: re.sub(r"[^a-z0-9]+", "", str(v).lower())  # noqa: E731
        hits = [k for k, v in opts.items() if norm(v) == norm(key)]
        if len(hits) == 1:
            x["correct_answer"], x["answer_note"] = hits[0], f"source gave the option text {key!r}; mapped to {hits[0]}"
            relabel_log[("key", "mapped_text_to_letter")] += 1
        else:
            x["correct_answer"], x["answer_note"] = None, f"source key {key[:40]!r} names no option; dropped"
            relabel_log[("key", "dropped_invalid")] += 1
    if JUNK.search(text):
        excluded = True
    if x.get("topic_id") is None:
        excluded = True
    x["facet"], x["excluded"], x["relabel_method"], x["tag_confidence"] = facet, excluded, how, conf
    if excluded:
        relabel_log[("excluded", x["section"])] += 1
    elif x.get("topic_id") != orig:
        relabel_log[("changed", x["section"], how)] += 1
    items.append(x)

LIVE = [x for x in items if not x["excluded"]]

# --------------------------------------------------------------------------
# 2. sittings (unit of observation): Tier-I 2016-17 complete section-papers
# --------------------------------------------------------------------------
def section_papers(pool, min_items):
    g = C.defaultdict(list)
    for x in pool:
        g[(x["paper_id"], x["section"])].append(x)
    return {k: sorted(v, key=lambda r: r["q_no"] or 0) for k, v in g.items() if len(v) >= min_items}


T1 = [x for x in LIVE if x["year"] in (2016, 2017) and x["tier"] == "tier-1" and x["section"] in ("gi", "ga", "qa", "en")]
SP = section_papers(T1, 20)


def facet_key(r):
    return f"{r['topic_id']}:{r['facet']}" if r.get("facet") and r["section"] == "ga" else None


def avg_rank(a):
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a))
    ranks[order] = np.arange(len(a))
    # average ties
    vals = np.asarray(a)[order]
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and vals[j + 1] == vals[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2
        i = j + 1
    return ranks


def spearman(a, b):
    ra, rb = avg_rank(a), avg_rank(b)
    if ra.std() == 0 or rb.std() == 0:
        return 0.0
    return float(np.corrcoef(ra, rb)[0, 1])


TEL = {}          # topic or facet -> telemetry
SECTIONS = {}
COUPLING = C.defaultdict(list)
for sec in ("gi", "ga", "qa", "en"):
    papers = [v for (pid, s), v in SP.items() if s == sec]
    keys = sorted({r["topic_id"] for p in papers for r in p} | {facet_key(r) for p in papers for r in p if facet_key(r)})
    idx = {k: i for i, k in enumerate(keys)}
    M = np.zeros((len(papers), len(keys)))
    pos = C.defaultdict(list)
    for i, p in enumerate(papers):
        n = len(p)
        for j, r in enumerate(p):
            M[i, idx[r["topic_id"]]] += 1
            pos[r["topic_id"]].append(j / max(n - 1, 1))
            fk = facet_key(r)
            if fk:
                M[i, idx[fk]] += 1
                pos[fk].append(j / max(n - 1, 1))
    size = np.array([len(p) for p in papers], dtype=float)[:, None]
    M25 = M / size * 25
    boot = np.array([M25[RNG.integers(0, len(papers), len(papers))].mean(0) for _ in range(3000)])
    lo, hi = np.percentile(boot, [5, 95], axis=0)
    mean, var = M25.mean(0), M25.var(0, ddof=1)
    k_present = (M > 0).sum(0)
    years = np.array([p[0]["year"] for p in papers])
    for k in keys:
        i = idx[k]
        disp = float(var[i] / mean[i]) if mean[i] > 0 else None
        band = None if disp is None else ("fixed-slot" if disp < 0.6 else "steady" if disp < 1.2 else "lottery")
        present = M25[:, i] > 0
        when_present = float(M25[present, i].mean()) if present.any() else 0.0
        if band == "lottery" and when_present >= 3.5 and present.mean() < 0.7:
            band = "block"   # arrives as a passage or a data set of several questions, or not at all
        by_year = {str(y): round(float(M25[years == y, i].mean()), 2) for y in sorted(set(years.tolist()))}
        TEL[k] = dict(
            section=sec, n_sittings=len(papers), slots_per_25=round(float(mean[i]), 2),
            ci90=[round(float(lo[i]), 2), round(float(hi[i]), 2)],
            sittings_present=int(k_present[i]), presence=round(float(k_present[i] / len(papers)), 2),
            presence_laplace=round(float((k_present[i] + 1) / (len(papers) + 2)), 2),
            dispersion=None if disp is None else round(disp, 2), band=band,
            position=round(float(np.mean(pos[k])), 2), position_sd=round(float(np.std(pos[k])), 2),
            when_present=round(when_present, 2), by_year=by_year,
        )
    # section-level entropy over topic ids only (facets would double count)
    tids = [k for k in keys if ":" not in k]
    p_bar = np.array([mean[idx[k]] for k in tids]) / 25
    p_bar = p_bar[p_bar > 0]
    H = float(-(p_bar * np.log2(p_bar)).sum())
    yc = C.Counter(years.tolist())
    SECTIONS[sec] = dict(name=SECTION_NAME[sec], n_sittings=len(papers), entropy_bits=round(H, 2),
                         effective_topics=round(2 ** H, 1), sittings_by_year={str(k): v for k, v in sorted(yc.items())},
                         mean_live_items=round(float(size.mean()), 1),
                         base=f"CGL {'-'.join(str(y)[-2:] if i else str(y) for i, y in enumerate(sorted(yc)))} Tier-I, "
                              f"{len(papers)} sittings")
    # coupling: within one year and complete sittings only, so a template change between years or
    # a missing figure item cannot masquerade as the setter swapping topics
    full = np.array([len(p) >= 24 for p in papers]) & (years == 2016)
    if full.sum() < 10:
        continue
    common = [k for k in tids if TEL[k]["presence"] >= 0.25]
    for a_i, a in enumerate(common):
        for b in common[a_i + 1:]:
            x_, y_ = M[full, idx[a]], M[full, idx[b]]
            rho = spearman(x_, y_)
            if abs(rho) < 0.45:
                continue
            perm = np.array([spearman(x_, RNG.permutation(y_)) for _ in range(600)])
            pval = float((np.abs(perm) >= abs(rho)).mean())
            if pval < 0.05:
                rel = "trade-off" if rho < 0 else "move together"
                COUPLING[a].append(dict(topic=b, rho=round(rho, 2), p=round(pval, 3), relation=rel,
                                        base=f"{int(full.sum())} complete 2016 sittings"))
                COUPLING[b].append(dict(topic=a, rho=round(rho, 2), p=round(pval, 3), relation=rel,
                                        base=f"{int(full.sum())} complete 2016 sittings"))

# --------------------------------------------------------------------------
# 3. near-duplicate stems across sittings (instruction boilerplate removed)
# --------------------------------------------------------------------------
SENT = re.compile(r"(?<=[.?:])\s+")
sent_freq = C.Counter()
for r in LIVE:
    body = " ".join((r["question_text"] or "").lower().split())
    sent_freq.update({w.strip() for w in SENT.split(body)})


def stem(r):
    body = " ".join((r["question_text"] or "").lower().split())
    return " ".join(w for w in SENT.split(body) if sent_freq[w.strip()] < 5)[:400]


def signature(r):
    o = r.get("options")
    vals = list(o.values()) if isinstance(o, dict) else (o if isinstance(o, list) else [])
    return (stem(r) + " || " + " | ".join(" ".join(str(v).lower().split()) for v in vals))[:600]


def structural_joints(tid: str, pool: list[dict]) -> list[dict]:
    rules = JOINT_RULES.get(tid)
    if not rules:
        return []
    hits = C.Counter()
    example = {}
    for r in pool:
        t = (r.get("question_text") or "").lower()
        name = next((nm for nm, pat in rules if re.search(pat, t)), "Other")
        hits[name] += 1
        example.setdefault(name, " ".join((r.get("question_text") or "").split())[:140])
    total = sum(hits.values())
    order = [nm for nm, _ in rules] + ["Other"]
    return [{"name": nm, "n": hits[nm], "share": round(hits[nm] / total, 3), "example": example.get(nm)}
            for nm in order if hits[nm]]


REPEATS, REPEAT_RATE = C.defaultdict(list), {}
for sec in ("gi", "ga", "qa", "en"):
    pool = [r for r in LIVE if r["section"] == sec and r["tier"] == "tier-1"]
    texts = [signature(r) for r in pool]
    keep = [i for i, t in enumerate(texts) if len(stem(pool[i])) > 25 or len(t) > 60]
    pool, texts = [pool[i] for i in keep], [texts[i] for i in keep]
    V = TfidfVectorizer(analyzer="char_wb", ngram_range=(4, 6), min_df=2).fit_transform(texts)
    S = cosine_similarity(V, dense_output=False).tocoo()
    parent = list(range(len(pool)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, s in zip(S.row, S.col, S.data):
        if a < b and s >= 0.85 and pool[a]["paper_id"] != pool[b]["paper_id"]:
            parent[find(a)] = find(b)
    clusters = C.defaultdict(list)
    for i in range(len(pool)):
        clusters[find(i)].append(i)
    hit = C.Counter()
    for members in clusters.values():
        if len(members) < 2:
            continue
        papers = {pool[i]["paper_id"] for i in members}
        if len(papers) < 2:
            continue
        lead = pool[members[0]]
        years = sorted({pool[i]["year"] for i in members})
        for i in members:
            hit[pool[i]["topic_id"]] += 1
        REPEATS[lead["topic_id"]].append(dict(
            facet=lead.get("facet"),
            text=" ".join(lead["question_text"].split())[:220], times=len(members), sittings=len(papers),
            years=years, ids=[pool[i]["id"] for i in members][:6],
            answer=next((pool[i].get("correct_answer") for i in members if pool[i].get("correct_answer")), None),
            options=lead.get("options")))
    tot = C.Counter(r["topic_id"] for r in pool)
    for t, n in tot.items():
        if n >= 15:
            REPEAT_RATE[t] = round(hit[t] / n, 3)
for t in REPEATS:
    REPEATS[t].sort(key=lambda c: (-len(c["years"]), -c["times"]))

# --------------------------------------------------------------------------
# 4. archetypes inside topics (NMF over stems) and topic similarity
# --------------------------------------------------------------------------
STOP = set(ENGLISH_STOP_WORDS) | {
    "following", "question", "questions", "given", "select", "choose", "correct", "alternative", "alternatives",
    "option", "options", "answer", "find", "value", "button", "click", "corresponding", "word", "words", "sentence",
    "best", "appropriate", "indicate", "number", "numbers", "respectively", "equal", "true", "statement"}
# Domain boilerplate: words every stem of a section carries, which tell the clustering nothing.
STOP |= {"india", "indian", "constitution", "constitutional", "following", "which", "among", "under",
         "known", "called"}

# Structural joints: where a topic's questions actually attach, bucketed by rule rather than by word clusters.
# First match wins. Add a topic here and its Joints row switches from word clusters to these buckets.
JOINT_RULES = {
    "ga.polity": [
        ("Amendments & Fundamental Rights/Duties",
         r"amendment|fundamental (right|dut)|right to |\bwrits?\b|quo.?warranto|certiorari|mandamus|habeas|"
         r"prohibition|preventive detention|justiciable|51 ?a\b|guaranteed|heart and soul"),
        ("Constitutional Bodies & Judiciary",
         r"supreme court|high court|\bjudge|judiciary|judicial|jurisdiction|chief justice|attorney general|"
         r"comptroller|auditor|\bcag\b|election commission|finance commission|public service commission|\bupsc\b|"
         r"tribunal|niti|planning commission|national development council|commission|law officer|\bcourts?\b|"
         r"interpret|provided in the constitution|constitutional bod"),
        ("Executive / President & Governor",
         r"president|governor|prime minister|chief minister|council of ministers|cabinet|executive|impeach|"
         r"ordinance|pardon|supreme command|appoint|all india services"),
        ("Parliament / Lok & Rajya Sabha",
         r"parliament|lok sabha|rajya sabha|speaker|money bill|\bbill\b|session|quorum|motion|question hour|"
         r"legislat|vidhan|anti.?defection|\bwhip\b|cut motion|token cut|secretariat|member"),
        ("Articles & Schedules",
         r"\barticle|schedule|\bpart [ivx]+|preamble|directive|emergency|federal|union|citizenship|residuary|"
         r"adopted from|taken from|borrowed|sovereignty|welfare|local government|panchayat|municipal"),
    ],
}

ARCH, SIMILAR = {}, {}
by_topic = C.defaultdict(list)
for r in LIVE:
    by_topic[r["topic_id"]].append(r)
for t, rs in by_topic.items():
    texts = [stem(r) or (r["question_text"] or "") for r in rs]
    if len(rs) < 25 or t.startswith("en."):
        continue
    try:
        vec = TfidfVectorizer(stop_words=list(STOP), ngram_range=(1, 2), min_df=2, max_df=0.6,
                              token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b")
        X = vec.fit_transform(texts)
    except ValueError:
        continue
    if X.shape[1] < 8:
        continue
    k = int(min(4, max(2, len(rs) // 20)))
    nmf = NMF(n_components=k, init="nndsvda", random_state=0, max_iter=600)
    W = nmf.fit_transform(X)
    terms = np.array(vec.get_feature_names_out())
    assign = W.argmax(1)
    arch = []
    for c in range(k):
        members = np.where(assign == c)[0]
        if len(members) == 0:
            continue
        top = terms[np.argsort(nmf.components_[c])[::-1][:6]].tolist()
        best = members[np.argsort(W[members, c])[::-1][:2]]
        arch.append(dict(terms=top, share=round(len(members) / len(rs), 2),
                         years=sorted({rs[i]["year"] for i in members if rs[i]["year"]}),
                         example_ids=[rs[i]["id"] for i in best]))
    ARCH[t] = sorted(arch, key=lambda a: -a["share"])

# similarity of topics by vocabulary (word level, all live items)
tids = sorted(t for t in by_topic if len(by_topic[t]) >= 8)
docs = [" ".join(stem(r) or (r["question_text"] or "") for r in by_topic[t]) for t in tids]
vec = TfidfVectorizer(stop_words=list(STOP), min_df=2, max_df=0.5, sublinear_tf=True,
                      token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b")
Xs = vec.fit_transform(docs)
Ssim = cosine_similarity(Xs)
for i, t in enumerate(tids):
    order = np.argsort(Ssim[i])[::-1]
    SIMILAR[t] = [dict(topic=tids[j], sim=round(float(Ssim[i, j]), 2)) for j in order
                  if j != i and tids[j].split(".")[1] != t.split(".")[1]][:4]

# --------------------------------------------------------------------------
# 5. option geometry: how close the wrong options sit to the right one
# --------------------------------------------------------------------------
NUM = re.compile(r"^-?\d+(\.\d+)?$")


def as_num(s):
    s = str(s).replace("Rs.", "").replace("Rs", "").replace("₹", "").replace("%", "").strip()
    if re.match(r"^\d{1,3}(,\d{2,3})+(\.\d+)?$", s):      # 1,20,000 or 120,000 but not 3,1,4,2
        s = s.replace(",", "")
    s = re.sub(r"\s*(cm|m|km|kg|days?|hours?|hrs?|years?|sq\.?\s*cm|cm2|m2|minutes?|min)\.?$", "", s, flags=re.I)
    if NUM.match(s):
        return float(s)
    m = re.match(r"^(-?\d+)\s*/\s*(\d+)$", s)
    if m and float(m.group(2)) != 0:
        return float(m.group(1)) / float(m.group(2))
    return None


TRAPS = {}
LETTER = C.Counter((r["section"], r.get("correct_answer")) for r in LIVE
                   if isinstance(r.get("options"), dict) and r.get("correct_answer") in (r.get("options") or {}))
for t, rs in by_topic.items():
    gaps = []
    if not t.startswith(("qa.", "gi.")):
        continue
    for r in rs:
        o, a = r.get("options"), r.get("correct_answer")
        if not isinstance(o, dict) or a not in o:
            continue
        vals = {k: as_num(v) for k, v in o.items()}
        if any(v is None for v in vals.values()) or len(vals) < 4:
            continue
        right = vals[a]
        if right == 0:
            continue
        wrong = [abs(v - right) / abs(right) for k, v in vals.items() if k != a]
        gaps.append(min(wrong))
    if len(gaps) >= 8:
        g = np.array(gaps)
        TRAPS[t] = dict(n=len(gaps), median_nearest_gap=round(float(np.median(g)), 3),
                        share_within_10pct=round(float((g <= 0.10).mean()), 2),
                        reading=("tight: compute exactly, estimation will land on a trap"
                                 if np.median(g) <= 0.10 else
                                 "loose: estimation and elimination usually separate the right option"
                                 if np.median(g) >= 0.25 else
                                 "mixed: estimate first, then verify the last digit or unit"))

# --------------------------------------------------------------------------
# 6. drift: 2011 OMR Tier-I share vs 2016-17 CBT Tier-I share
# --------------------------------------------------------------------------
DRIFT = {}
for sec in ("gi", "ga", "qa", "en"):
    old = [x for x in LIVE if x["year"] == 2011 and x["tier"] == "tier-1" and x["section"] == sec
           and x.get("tag_confidence") != "low"]
    new = [x for x in T1 if x["section"] == sec]
    if len(old) < 30:
        continue
    co, cn = C.Counter(x["topic_id"] for x in old), C.Counter(x["topic_id"] for x in new)
    for t in set(co) | set(cn):
        so, sn = co[t] / len(old), cn[t] / len(new)
        DRIFT[t] = dict(share_2011=round(so, 3), share_2016_17=round(sn, 3), delta_per_25=round((sn - so) * 25, 2),
                        n_2011=co[t], n_2016_17=cn[t], base_2011=len(old),
                        quality="weak: the 2011 OMR scans lost figure items and fused columns")

# --------------------------------------------------------------------------
# 7. Tier-II 2016 (small sample, kept separate)
# --------------------------------------------------------------------------
TIER2 = {}
t2 = [x for x in LIVE if x["year"] == 2016 and x["tier"] == "tier-2"]
for sec in ("qa", "en"):
    pool = [x for x in t2 if x["section"] == sec]
    papers = {x["paper_id"] for x in pool}
    cnt = C.Counter(x["topic_id"] for x in pool)
    for t, n in cnt.items():
        TIER2[t] = dict(share=round(n / len(pool), 3), n=n, base=len(pool), papers=len(papers))

# --------------------------------------------------------------------------
# 8. leverage over the prerequisite graph
# --------------------------------------------------------------------------
kids, parents, related_out = C.defaultdict(list), C.defaultdict(list), C.defaultdict(list)
for e in DEP:
    if e["type"] == "related":
        related_out[e["from"]].append(e["to"])
    if e["type"] == "prerequisite":
        kids[e["from"]].append(e["to"])
        parents[e["to"]].append(e["from"])
rate = {k: v["slots_per_25"] for k, v in TEL.items() if ":" not in k}


def downstream(t, d=1, seen=None):
    seen = seen if seen is not None else {t}
    tot = 0.0
    for k in kids[t]:
        if k in seen:
            continue
        seen.add(k)
        tot += rate.get(k, 0) * 0.5 ** d + downstream(k, d + 1, seen)
    return tot


# --------------------------------------------------------------------------
# 9. exam facts (official figures only, as stored in the dataset)
# --------------------------------------------------------------------------
def slim_cycle(r):
    keep = {k: r.get(k) for k in ("cycle", "cycle_year", "record_type", "tiers", "pattern", "vacancies",
                                   "applicants", "selected", "normalization", "confidence", "gaps",
                                   "tier1_shortlists")}
    v = keep.get("vacancies")
    if isinstance(v, dict) and "post_wise" in v:
        keep["vacancies"] = {k: v[k] for k in v if k != "post_wise"}
    cuts = r.get("cut_offs") or []
    keep["cut_offs"] = [{k: c.get(k) for k in ("stage", "list", "category", "marks", "candidates_available")}
                        for c in cuts if not c.get("uncertain")]
    tl = (r.get("dates") or {}).get("timeline_events") or []
    keep["timeline"] = [{k: e.get(k) for k in ("date", "event", "confidence")} for e in tl][:12]
    return keep


cycles = {str(r.get("cycle_year") or r.get("cycle")): slim_cycle(r) for r in META}
key_events = [{k: e.get(k) for k in ("date", "type", "title", "description", "cycle", "confidence")}
              for e in EVENTS if e.get("type") in ("pattern_change", "syllabus_change", "normalization", "policy",
                                                   "reexam", "leak_or_integrity", "court")]
p26 = (cycles.get("2026") or {}).get("pattern") or {}
t1p = p26.get("tier_1") or {}
q_marks = (t1p.get("marks") or 200) / (t1p.get("questions") or 100)
neg = t1p.get("negative_marking") or 0.5
guess = {
    "rule": f"Tier-I: +{q_marks:g} for a right answer, -{neg:g} for a wrong one, 4 options.",
    "blind_guess_ev": round(0.25 * q_marks - 0.75 * neg, 3),
    "one_option_eliminated_ev": round(q_marks / 3 - 2 * neg / 3, 3),
    "two_options_eliminated_ev": round(q_marks / 2 - neg / 2, 3),
    "reading": "Expected marks per attempt, from first principles. Positive means the attempt pays on average; "
               "it says nothing about any single question.",
}
letters = {s: {k: LETTER[(s, k)] for k in "ABCD"} for s in ("gi", "ga", "qa", "en")}

# --------------------------------------------------------------------------
# 10. assemble topics + forensic lines
# --------------------------------------------------------------------------
era_ids = {e["era_id"]: e for e in SYL["eras"]}


def topic_eras(t):
    hit = []
    for e in SYL["eras"]:
        if t in json.dumps(e["tree"]):
            hit.append(e["era_id"])
    return hit


added_in, removed_in = {}, {}
LAST_NOTICE = max(v["year"] for v in SYL["syllabus_versions"])
for v in SYL["syllabus_versions"]:
    for t in v.get("removed") or []:
        removed_in.setdefault(t, v["year"])
    for t in v.get("added") or []:
        added_in.setdefault(t, v["year"])
    for t in v.get("listed_explicitly") or []:
        added_in.setdefault(t, v["year"])


def forensic(k, tel):
    name = k
    rep = REPEAT_RATE.get(k.split(":")[0])
    lev = tel.get("leverage")
    return (f"{name} | {tel['slots_per_25']}/25 [{tel['ci90'][0]},{tel['ci90'][1]}] | in "
            f"{tel['sittings_present']}/{tel['n_sittings']} sittings | {tel['band']} (D={tel['dispersion']}) | "
            f"pos~{tel['position']} | repeat={'n<15' if rep is None else rep} | lev={lev} | base: {SECTIONS[tel['section']]['base']}")


all_ids = set(TOPIC) | {k for k in TEL}
topics_out = {}
counts_all = C.Counter(x["topic_id"] for x in LIVE)
answered = C.Counter(x["topic_id"] for x in LIVE if x.get("correct_answer"))
for k in sorted(all_ids):
    base = k.split(":")[0]
    meta = TOPIC.get(base, {})
    tel = dict(TEL[k]) if k in TEL else None
    if tel and ":" not in k:
        tel["leverage"] = round(rate.get(k, 0) + downstream(k), 2)
    elif tel:
        tel["leverage"] = tel["slots_per_25"]
    rec = dict(
        id=k, name=(meta.get("name") or base) + (f" ({k.split(':')[1]})" if ":" in k else ""),
        short=SHORT.get(k) or re.split(r"[(,/]", meta.get("name") or base)[0].strip(),
        section=meta.get("section") or base.split(".")[0], parent=base if ":" in k else None,
        official_labels=meta.get("official_labels") or [], first_listed=meta.get("first_listed"),
        added_or_named_in=added_in.get(base), removed_in=removed_in.get(base), last_notice=LAST_NOTICE,
        eras=topic_eras(base),
        n_items=sum(1 for x in LIVE if x["topic_id"] == base and (":" not in k or x.get("facet") == k.split(":")[1])),
        n_answered=answered[base] if ":" not in k else None,
        telemetry=tel, tier2_2016=TIER2.get(base) if ":" not in k else None,
        drift=DRIFT.get(base) if ":" not in k else None,
        archetypes=ARCH.get(base, []) if ":" not in k else [],
        joints=structural_joints(base, [x for x in LIVE if x["topic_id"] == base]) if ":" not in k else [],
        similar=SIMILAR.get(base, []) if ":" not in k else [],
        coupling=COUPLING.get(base, []) if ":" not in k else [],
        prerequisites=parents.get(base, []), unlocks=kids.get(base, []), related=related_out.get(base, []),
        repeat_rate=REPEAT_RATE.get(base),
        recurring=[c for c in REPEATS.get(base, []) if ":" not in k or c.get("facet") == k.split(":")[1]][:5],
        option_geometry=TRAPS.get(base),
        forensic_line=forensic(k, tel) if tel else
        f"{k} | no observation in the sampled Tier-I sittings (2016-17) | base: CGL 2016-17 Tier-I; "
        f"absence here is a gap in the sample, not proof it is never asked",
    )
    topics_out[k] = rec

# section skeletons (ordered by mean position, topics only)
for sec in SECTIONS:
    rows = [topics_out[k] for k in topics_out if topics_out[k]["telemetry"] and topics_out[k]["section"] == sec
            and ":" not in k and topics_out[k]["telemetry"]["slots_per_25"] >= 0.3]
    rows.sort(key=lambda r: r["telemetry"]["position"])
    SECTIONS[sec]["skeleton"] = [dict(topic=r["id"], name=r["name"], slots=r["telemetry"]["slots_per_25"],
                                      band=r["telemetry"]["band"], position=r["telemetry"]["position"],
                                      presence=r["telemetry"]["presence"]) for r in rows]
    SECTIONS[sec]["bank_first"] = [r["id"] for r in sorted(
        rows, key=lambda r: -(r["telemetry"]["slots_per_25"] * (1.0 if r["telemetry"]["band"] == "fixed-slot" else
                                                               0.75 if r["telemetry"]["band"] == "steady" else 0.5)))][:6]

# keyword-tagger precision on GA, measured against the annotations
ga_src = [(x, annotations[x["id"]]) for x in Q if x["section"] == "ga" and x["id"] in annotations
          and method_of(x) == "keyword_section"]
alias = {"ga.indian_constitution": "ga.polity"}
agree = sum(1 for x, a in ga_src if alias.get(x.get("topic_id"), x.get("topic_id")) == a.get("topic_id"))

audit = dict(
    relabelled={"|".join(map(str, k)): v for k, v in sorted(relabel_log.items())},
    excluded_total=sum(v for k, v in relabel_log.items() if k[0] == "excluded"),
    ga_keyword_tagger_agreement=dict(n=len(ga_src), agree=agree,
                                     rate=round(agree / max(len(ga_src), 1), 3)),
    ga_umbrella_items_relabelled=sum(1 for x in Q if x["section"] == "ga" and method_of(x) == "section_umbrella_low"),
)

memory = dict(
    schema="trinity.memory/1",
    built_on=dt.date.today().isoformat(),
    scope=("Telemetry: CGL 2016-17 Tier-I, complete section-papers (>=20 of 25 live items). "
           "Drift: CGL 2011 Tier-I. Tier-II: CGL 2016 only."),
    caveat=("Retrospective sample statistics from real past papers. Not a forecast. 2018-2026 papers are absent "
            "from the free sources; current-pattern facts come from official notices."),
    sections=SECTIONS, topics=topics_out,
    exam=dict(cycles=cycles, key_events=key_events, guess_ev=guess, answer_letters=letters,
              syllabus_versions=SYL["syllabus_versions"], eras=[{k: e[k] for k in ("era_id", "years", "label")}
                                                                 for e in SYL["eras"]]),
    audit=audit,
    counts=dict(items=len(items), live=len(LIVE), answered=sum(1 for x in LIVE if x.get("correct_answer")),
                sittings={s: SECTIONS[s]["n_sittings"] for s in SECTIONS}),
)
def no_em_dash(v):
    """Trinity's own metadata never carries em dashes (house style). Question text in items.jsonl.gz is left
    exactly as the paper printed it."""
    if isinstance(v, str):
        return v.replace(" \u2014 ", ": ").replace("\u2014", "-")
    if isinstance(v, list):
        return [no_em_dash(x) for x in v]
    if isinstance(v, dict):
        return {k: no_em_dash(x) for k, x in v.items()}
    return v


memory = no_em_dash(memory)
OUT.mkdir(parents=True, exist_ok=True)
json.dump(memory, open(OUT / "memory.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

KEEP = ("id", "year", "tier", "paper", "date", "shift", "section", "topic_id", "facet", "question_text", "options",
        "correct_answer", "answer_note", "answer_source", "source_url", "has_figure", "q_no", "paper_id", "tag_confidence",
        "relabel_method", "excluded", "extraction_method")
with gzip.open(OUT / "items.jsonl.gz", "wt", encoding="utf-8") as f:
    for x in items:
        f.write(json.dumps({k: x.get(k) for k in KEEP}, ensure_ascii=False) + "\n")

# --------------------------------------------------------------------------
# 11. audit document
# --------------------------------------------------------------------------
lines = ["# Bernoulli's audit of the source dataset", "",
         f"Built {memory['built_on']}. Generated by `build/bernoulli_precompute.py`; do not edit by hand.", "",
         "Bernoulli measures nothing until it has checked what it is measuring. These are the places where the "
         "source tags were wrong or too coarse, and what was done about each.", "",
         "## Relabelled or excluded items", "", "| what | section | method | items |", "|---|---|---|---:|"]
for k, v in sorted(relabel_log.items()):
    if k[0] == "excluded":
        lines.append(f"| excluded | {k[1]} | junk, misfiled or unreadable | {v} |")
    elif k[0] == "key":
        what = ("answer key given as option text, mapped to its letter" if k[1] == "mapped_text_to_letter"
                else "answer key naming no option, dropped to null")
        lines.append(f"| key fixed | all | {what} | {v} |")
    else:
        lines.append(f"| relabelled | {k[1]} | {k[2]} | {v} |")
g = audit["ga_keyword_tagger_agreement"]
lines += ["", "## Findings", "",
          "1. **Reasoning (GI), 2016-17:** most items had inherited the first instruction of their section, so "
          "coding, ages and figure counting were all tagged *analogy*. Relabelled by pattern rules, and the "
          "leftovers by hand annotation.",
          "2. **English:** *fill in the blanks* had swallowed idioms and one-word substitution, and "
          "*comprehension* had swallowed cloze passages. The instruction text travels with each item, so "
          "instruction rules relabel all of them.",
          f"3. **General Awareness:** {audit['ga_umbrella_items_relabelled']} items sat under one umbrella "
          "(`ga.environment_society`). All 865 GA items were annotated by hand into the syllabus headings, "
          "with science split into physics, chemistry and biology and history into ancient, medieval and modern. "
          f"Where the source tagger had used a keyword, it agreed with the annotation {g['agree']} of {g['n']} times "
          f"({g['rate']:.0%}).",
          "4. **2011 OMR scans:** two-column layouts fused pairs of questions into one record, and 63 items filed "
          "under Reasoning are GA, Quant or English questions. Excluded from the counts; the 2011 GA items are "
          "labelled by their leading stem and carry low confidence.",
          "5. **Quant answer-key fragments** and image-only stems (`Description: http...`) were parsed as "
          "questions. Excluded.", "",
          "## What annotation means here", "",
          "Labels with `relabel_method = llm_annotation` were assigned by Claude while building Trinity, one item at "
          "a time, from the question text and options. They are study tags, not official SSC tags. The files are in "
          "`data/annotations/` and can be corrected by hand; the build picks up any change."]
DOCS.mkdir(exist_ok=True)
(DOCS / "AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
(OUT / "AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

print(json.dumps({s: {k: v for k, v in SECTIONS[s].items() if k not in ("skeleton", "bank_first")}
                  for s in SECTIONS}))
print(json.dumps(audit, indent=1))
print("memory.json", round((OUT / "memory.json").stat().st_size / 1024), "KB;",
      "items.jsonl.gz", round((OUT / "items.jsonl.gz").stat().st_size / 1024), "KB")
