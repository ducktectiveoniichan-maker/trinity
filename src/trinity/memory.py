"""Static memory: what Bernoulli precomputed, loaded once, plus a resolver that
maps whatever the user typed ("pnl", "blood relation", "ancient history",
"quant") onto topic ids, a section, or the exam as a whole."""
from __future__ import annotations

import functools
import gzip
import json
import math
import re
from dataclasses import dataclass, field
from importlib import resources

SECTIONS = {"gi": "General Intelligence & Reasoning", "ga": "General Awareness",
            "qa": "Quantitative Aptitude", "en": "English Comprehension"}


@functools.lru_cache(maxsize=1)
def memory() -> dict:
    with resources.files("trinity.data").joinpath("memory.json").open("r", encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def items() -> list[dict]:
    with resources.files("trinity.data").joinpath("items.jsonl.gz").open("rb") as raw:
        with gzip.open(raw, "rt", encoding="utf-8") as f:
            return [json.loads(line) for line in f]


@functools.lru_cache(maxsize=1)
def items_by_topic() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for it in items():
        if it.get("excluded"):
            continue
        out.setdefault(it["topic_id"], []).append(it)
        if it.get("facet") and it["section"] == "ga":
            out.setdefault(f"{it['topic_id']}:{it['facet']}", []).append(it)
    return out


def topic(tid: str) -> dict | None:
    return memory()["topics"].get(tid)


# --------------------------------------------------------------------------
# resolver
# --------------------------------------------------------------------------
SECTION_ALIASES = {
    "gi": ["reasoning", "general intelligence", "logical reasoning", "intelligence", "gi"],
    "ga": ["general awareness", "general knowledge", "gk", "ga", "general studies"],
    "qa": ["quant", "quantitative aptitude", "quantitative", "maths", "math", "mathematics", "aptitude",
           "qa", "numerical ability"],
    "en": ["english", "english comprehension", "english language", "verbal", "en"],
}

EXAM_WORDS = ["exam pattern", "pattern", "syllabus", "cut off", "cutoff", "cut-off", "vacancy", "vacancies",
              "normalisation", "normalization", "negative marking", "marking scheme", "exam date", "tier 1",
              "tier-i", "tier i", "whole exam", "full exam", "study plan", "plan", "strategy", "timetable",
              "schedule", "time table", "roadmap", "where do i start", "how to prepare", "preparation"]

TOPIC_ALIASES = {
    # Quantitative Aptitude
    "percentage": "qa.percentage", "percentages": "qa.percentage", "percent": "qa.percentage",
    "profit and loss": "qa.profit_loss", "profit loss": "qa.profit_loss", "profit": "qa.profit_loss",
    "pnl": "qa.profit_loss", "p&l": "qa.profit_loss", "cost price": "qa.profit_loss", "selling price": "qa.profit_loss",
    "discount": "qa.discount", "marked price": "qa.discount", "successive discount": "qa.discount",
    "simple interest": "qa.interest.simple", "si": "qa.interest.simple",
    "compound interest": "qa.interest.compound", "ci": "qa.interest.compound", "interest": "qa.interest",
    "ratio and proportion": "qa.ratio_proportion", "ratio": "qa.ratio_proportion", "proportion": "qa.ratio_proportion",
    "partnership": "qa.partnership", "mixture": "qa.mixture_alligation", "alligation": "qa.mixture_alligation",
    "average": "qa.averages", "averages": "qa.averages",
    "time and work": "qa.time_work", "time work": "qa.time_work", "work and wages": "qa.time_work",
    "pipes and cisterns": "qa.time_work", "pipes": "qa.time_work", "cistern": "qa.time_work",
    "time and distance": "qa.time_distance", "time speed distance": "qa.time_distance", "speed": "qa.time_distance",
    "tsd": "qa.time_distance", "trains": "qa.time_distance", "train": "qa.time_distance", "boats": "qa.time_distance",
    "boats and streams": "qa.time_distance", "relative speed": "qa.time_distance",
    "number system": "qa.number_system", "numbers": "qa.number_system", "lcm": "qa.number_system",
    "hcf": "qa.number_system", "remainder": "qa.number_system", "remainders": "qa.number_system",
    "divisibility": "qa.number_system", "unit digit": "qa.number_system",
    "simplification": "qa.square_roots", "square root": "qa.square_roots", "square roots": "qa.square_roots",
    "surds": "qa.algebra.surds", "indices": "qa.square_roots", "approximation": "qa.square_roots",
    "algebra": "qa.algebra.identities", "algebraic identities": "qa.algebra.identities",
    "identities": "qa.algebra.identities", "polynomial": "qa.algebra.identities",
    "geometry": "qa.geometry.triangle_centres", "triangle": "qa.geometry.triangle_centres",
    "triangles": "qa.geometry.triangle_centres", "centroid": "qa.geometry.triangle_centres",
    "circle": "qa.geometry.circle", "circles": "qa.geometry.circle", "tangent": "qa.geometry.circle",
    "quadrilateral": "qa.geometry.quadrilaterals", "quadrilaterals": "qa.geometry.quadrilaterals",
    "polygon": "qa.geometry.polygons", "mensuration": "qa.mensuration", "volume": "qa.mensuration",
    "surface area": "qa.mensuration", "trigonometry": "qa.trig.ratios", "trigo": "qa.trig.ratios",
    "trig": "qa.trig.ratios", "heights and distances": "qa.trig.heights_distances",
    "height and distance": "qa.trig.heights_distances",
    "data interpretation": "qa.data.tables_graphs", "di": "qa.data.tables_graphs",
    "pie chart": "qa.data.pie_chart", "bar graph": "qa.data.bar_diagram", "histogram": "qa.data.histogram",
    "probability": "qa.simple_probability", "mean median mode": "qa.central_tendency",
    "central tendency": "qa.central_tendency",
    # Reasoning
    "analogy": "gi.analogy", "analogies": "gi.analogy", "classification": "gi.classification",
    "odd one out": "gi.classification", "odd man out": "gi.classification",
    "series": "gi.series", "letter series": "gi.series", "number series": "gi.series.number",
    "coding decoding": "gi.coding_decoding", "coding-decoding": "gi.coding_decoding", "coding": "gi.coding_decoding",
    "matrix": "gi.coding_decoding", "blood relation": "gi.relationship_concepts",
    "blood relations": "gi.relationship_concepts", "family tree": "gi.relationship_concepts",
    "direction": "gi.space_orientation", "directions": "gi.space_orientation", "direction sense": "gi.space_orientation",
    "ranking": "gi.arithmetical_reasoning", "order and ranking": "gi.arithmetical_reasoning",
    "calendar": "gi.arithmetical_reasoning", "clock": "gi.arithmetical_reasoning",
    "seating arrangement": "gi.analysis", "seating": "gi.analysis",
    "syllogism": "gi.syllogism", "statement and conclusion": "gi.statement_conclusion",
    "statement conclusion": "gi.statement_conclusion", "venn diagram": "gi.venn_diagrams", "venn": "gi.venn_diagrams",
    "mirror image": "gi.space_visualization", "water image": "gi.space_visualization", "dice": "gi.space_visualization",
    "cube": "gi.space_visualization", "paper folding": "gi.pattern_folding", "paper cutting": "gi.pattern_folding",
    "embedded figure": "gi.embedded_figures", "embedded figures": "gi.embedded_figures",
    "figure counting": "gi.observation", "counting triangles": "gi.observation",
    "pattern completion": "gi.pattern_completion", "word formation": "gi.word_building",
    "word building": "gi.word_building", "mathematical operations": "gi.symbolic_operations",
    "sign interchange": "gi.symbolic_operations", "missing number": "gi.numerical_operations",
    "dictionary order": "gi.series.semantic", "logical sequence": "gi.series.semantic",
    # English
    "synonym": "en.synonyms", "synonyms": "en.synonyms", "antonym": "en.antonyms", "antonyms": "en.antonyms",
    "spelling": "en.spellings", "spellings": "en.spellings", "idioms": "en.idioms_phrases",
    "idiom": "en.idioms_phrases", "idioms and phrases": "en.idioms_phrases", "phrases": "en.idioms_phrases",
    "one word substitution": "en.one_word_substitution", "ows": "en.one_word_substitution",
    "error spotting": "en.error_spotting", "spotting errors": "en.error_spotting", "spot the error": "en.error_spotting",
    "sentence improvement": "en.sentence_improvement", "fill in the blanks": "en.fill_blanks",
    "fill the blanks": "en.fill_blanks", "blanks": "en.fill_blanks", "cloze": "en.cloze", "cloze test": "en.cloze",
    "reading comprehension": "en.comprehension", "comprehension": "en.comprehension", "rc": "en.comprehension",
    "passage": "en.comprehension", "active passive": "en.voice", "active and passive": "en.voice", "voice": "en.voice",
    "narration": "en.narration", "direct indirect": "en.narration", "reported speech": "en.narration",
    "para jumbles": "en.para_jumbles", "parajumbles": "en.para_jumbles", "sentence rearrangement": "en.para_jumbles",
    "jumbled sentences": "en.para_jumbles", "vocabulary": "en.vocabulary", "grammar": "en.grammar",
    # General Awareness
    "history": "ga.history", "ancient history": "ga.history:ancient", "ancient india": "ga.history:ancient",
    "medieval history": "ga.history:medieval", "medieval": "ga.history:medieval", "mughal": "ga.history:medieval",
    "modern history": "ga.history:modern", "freedom struggle": "ga.history:modern",
    "national movement": "ga.history:modern", "geography": "ga.geography", "polity": "ga.polity",
    "constitution": "ga.polity", "indian constitution": "ga.polity", "economy": "ga.economy",
    "economics": "ga.economy", "indian economy": "ga.economy", "science": "ga.everyday_science",
    "general science": "ga.everyday_science", "everyday science": "ga.everyday_science",
    "physics": "ga.everyday_science:physics", "chemistry": "ga.everyday_science:chemistry",
    "biology": "ga.everyday_science:biology", "current affairs": "ga.current_events",
    "current events": "ga.current_events", "sports": "ga.sports", "culture": "ga.culture",
    "art and culture": "ga.culture", "dance": "ga.culture", "static gk": "ga.static_gk",
    "books and authors": "ga.static_gk", "environment": "ga.environment_society", "ecology": "ga.environment_society",
    "government schemes": "ga.general_policy", "schemes": "ga.general_policy",
    "science and technology": "ga.scientific_research", "space": "ga.scientific_research",
    "inventions": "ga.scientific_research", "computer": "ck.computer_basics", "computers": "ck.computer_basics",
    "computer awareness": "ck.computer_basics", "computer knowledge": "ck.computer_basics",
    "neighbouring countries": "ga.neighbouring_countries",
}


def _norm(s: str) -> str:
    s = s.lower().replace("&", " and ").replace("-", " ")
    s = re.sub(r"[^a-z0-9: .]+", " ", s)
    return " " + " ".join(s.split()) + " "


@dataclass
class Resolution:
    kind: str                      # "topic" | "section" | "exam" | "unknown"
    id: str | None = None          # topic id, facet id or section code
    also: list[str] = field(default_factory=list)
    matched: str | None = None
    note: str | None = None

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v not in (None, [], "")}


@functools.lru_cache(maxsize=1)
def _bm25_index():
    docs = {}
    for tid, rec in memory()["topics"].items():
        words = [rec["name"], tid.replace(".", " ").replace("_", " ").replace(":", " ")]
        words += rec.get("official_labels") or []
        for a in rec.get("archetypes") or []:
            words += a["terms"]
        docs[tid] = _norm(" ".join(words)).split()
    n = len(docs)
    avg = sum(len(d) for d in docs.values()) / max(n, 1)
    df: dict[str, int] = {}
    for d in docs.values():
        for w in set(d):
            df[w] = df.get(w, 0) + 1
    return docs, df, n, avg


def _bm25(query: str, k1: float = 1.4, b: float = 0.75) -> list[tuple[str, float]]:
    docs, df, n, avg = _bm25_index()
    q = [w for w in _norm(query).split() if len(w) > 1]
    scores = []
    for tid, d in docs.items():
        s = 0.0
        for w in q:
            f = d.count(w)
            if not f:
                continue
            idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
            s += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(d) / avg))
        if s > 0:
            scores.append((tid, s))
    return sorted(scores, key=lambda x: -x[1])


def resolve(query: str) -> Resolution:
    raw = (query or "").strip()
    if not raw:
        return Resolution("exam", note="empty query: treated as the whole exam")
    topics = memory()["topics"]
    if raw in topics:
        return Resolution("topic", raw, matched=raw)
    if raw in SECTIONS:
        return Resolution("section", raw, matched=raw)
    q = _norm(raw)
    hits = []
    for phrase, tid in TOPIC_ALIASES.items():
        if f" {phrase} " in q:
            hits.append((len(phrase), phrase, tid))
    if hits:
        hits.sort(reverse=True)
        primary = hits[0]
        also = []
        for _, _, tid in hits[1:]:
            if tid != primary[2] and tid not in also and not primary[2].startswith(tid):
                also.append(tid)
        return Resolution("topic", primary[2], also=also[:3], matched=primary[1])
    for sec, names in SECTION_ALIASES.items():
        for nm in names:
            if f" {nm} " in q:
                return Resolution("section", sec, matched=nm)
    for w in EXAM_WORDS:
        if f" {w} " in q:
            return Resolution("exam", matched=w)
    ranked = _bm25(raw)
    if ranked and ranked[0][1] >= 2.0:
        return Resolution("topic", ranked[0][0], also=[t for t, _ in ranked[1:4]], matched="bm25",
                          note="matched by keyword search; check the topic name")
    return Resolution("unknown", also=[t for t, _ in ranked[:5]],
                      note="no SSC CGL topic matched; pass a topic id from trinity://topics")


def children_with_data(tid: str) -> list[str]:
    """For umbrella ids with no telemetry of their own (en.vocabulary, en.grammar, qa.interest),
    the observed children carry the signal."""
    rec = topic(tid) or {}
    out = []
    for k in (rec.get("unlocks") or []) + (rec.get("related") or []):
        r = topic(k)
        if r and r.get("telemetry"):
            out.append(k)
    return out
