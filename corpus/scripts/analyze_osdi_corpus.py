#!/usr/bin/env python3
"""Quantitative analysis of OSDI '22-'26 corpus (346 abstracts + ~60 full texts)."""
import json, os, re, statistics as st
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
cat = json.load(open(os.path.join(ROOT, "osdi_2022_2026_catalog.json")))
man = json.load(open(os.path.join(ROOT, "selected_fulltext_manifest.json")))


def q(vals, p):
    vals = sorted(vals)
    if not vals:
        return None
    k = (len(vals) - 1) * p
    f = int(k); c = min(f + 1, len(vals) - 1)
    return round(vals[f] + (vals[c] - vals[f]) * (k - f), 2)


def summ(vals):
    if not vals:
        return {}
    return {"n": len(vals), "mean": round(st.mean(vals), 2), "p25": q(vals, .25), "median": q(vals, .5), "p75": q(vals, .75)}


def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0

# ---------- Stage A: titles & abstracts (346) ----------
A = {"count": len(cat)}
A["per_year"] = dict(sorted(Counter(c["year"] for c in cat).items()))
A["per_track"] = dict(Counter(c["track"] for c in cat))
track_year = defaultdict(Counter)
for c in cat:
    track_year[c["year"]][c["track"]] += 1
A["track_share_by_year_pct"] = {y: {t: pct(n, sum(cnt.values())) for t, n in cnt.items()} for y, cnt in sorted(track_year.items())}

titles = [c["title"] for c in cat]
A["title_words"] = summ([len(t.split()) for t in titles])
A["title_colon_pct"] = pct(sum(1 for t in titles if ":" in t), len(titles))
A["title_colon_pct_by_year"] = {y: pct(sum(1 for c in cat if c["year"] == y and ":" in c["title"]), sum(1 for c in cat if c["year"] == y)) for y in sorted(set(c["year"] for c in cat))}
sub = [t.split(":", 1)[1].strip() for t in titles if ":" in t]
def sub_kind(s):
    w = s.split()[0].lower() if s.split() else ""
    if w.endswith("ing"): return "gerund (Doing X ...)"
    if w in ("a", "an", "the"): return "article + noun phrase"
    if w in ("towards", "toward"): return "towards"
    if w in ("how", "why", "what", "when", "can", "do", "does", "is"): return "question/how-why"
    if w in ("for", "with", "via", "on", "in", "using", "to"): return "preposition-led"
    return "other (noun phrase etc.)"
A["subtitle_kind_pct"] = {k: pct(v, len(sub)) for k, v in Counter(sub_kind(s) for s in sub).most_common()}
heads = [t.split(":", 1)[0].strip() for t in titles if ":" in t]
A["system_name_one_word_pct"] = pct(sum(1 for h in heads if len(h.split()) == 1), len(heads))
A["subtitle_top_words"] = Counter(w.lower() for s in sub for w in re.findall(r"[A-Za-z\-]+", s)).most_common(40)

abs_words = [len(c["abstract"].split()) for c in cat]
abs_sents = [len(re.split(r"(?<=[.!?])\s+(?=[A-Z])", c["abstract"])) for c in cat]
A["abstract_words"] = summ(abs_words)
A["abstract_sentences"] = summ(abs_sents)
A["abstract_words_by_year"] = {y: summ([len(c["abstract"].split()) for c in cat if c["year"] == y]) for y in sorted(set(c["year"] for c in cat))}
A["abstract_words_best_papers"] = summ([len(c["abstract"].split()) for c in cat if c["best_paper"]])

CUES = {
    "problem_pivot (however/unfortunately/but/yet)": r"\b(however|unfortunately|but |yet |fail|struggle|inefficien|bottleneck|overhead|challeng|difficult|costly|limit)",
    "prior_work (existing/prior/state-of-the-art/current)": r"\b(existing|prior|state-of-the-art|current (systems|approaches|solutions)|today|conventional|traditional|previous)",
    "insight (key insight/observe/observation/we find)": r"\b(key insight|insight|observ|we find|we show that|we argue|we identify|we realize|rely on|based on the)",
    "we_verb_present (we present/propose/design/introduce/build)": r"\bwe (present|propose|design|introduce|build|develop|describe|show|advocate|develop)",
    "named_system (X is a/provides/...)": r"^[A-Z][A-Za-z0-9\-]+ (is|provides|enables|allows|achieves|uses|introduces|combines|leverages)\b",
    "implementation_eval (implement/evaluate/deploy/experiments)": r"\b(implement|evaluat|deploy|experiment|prototype|testbed|production)",
    "quant_speedup (3.2x / 3.2×)": r"\d+(\.\d+)?\s?(x|×|\u00d7)\b|orders? of magnitude|\d+(\.\d+)?\s?percent|\d+(\.\d+)?%",
    "production/real-world": r"production|in-the-wild|real-world|open-source|deployed|in use at",
}
A["abstract_cue_pct_of_papers"] = {k: pct(sum(1 for c in cat if re.search(p, c["abstract"], re.I | re.M)), len(cat)) for k, p in CUES.items()}
A["abstract_cue_pct_by_year"] = {y: {k: pct(sum(1 for c in cat if c["year"] == y and re.search(p, c["abstract"], re.I | re.M)), sum(1 for c in cat if c["year"] == y)) for k, p in CUES.items() if k.startswith(("quant", "insight", "production"))} for y in sorted(set(c["year"] for c in cat))}
A["abstract_last_sentence_has_numbers_pct"] = pct(sum(1 for c in cat if re.search(r"\d", re.split(r"(?<=[.!?])\s+(?=[A-Z])", c["abstract"])[-1])), len(cat))
A["abstract_has_numbers_pct"] = pct(sum(1 for c in cat if re.search(r"\d", c["abstract"])), len(cat))
vague = r"\b(very|extremely|highly|significantly|dramatically|novel|revolutionary|obviously|clearly|tremendous)\b"
A["abstract_vague_word_per_1000w"] = round(1000 * sum(len(re.findall(vague, c["abstract"], re.I)) for c in cat) / max(1, sum(abs_words)), 2)
A["abstract_vague_top"] = Counter(m.lower() for c in cat for m in re.findall(vague, c["abstract"], re.I)).most_common(10)
A["best_paper_titles"] = [(c["year"], c["id"], c["title"]) for c in cat if c["best_paper"]]
A["abstract_first_words_top"] = Counter(" ".join(c["abstract"].split()[:2]) for c in cat).most_common(15)

# ---------- Stage B: full texts ----------
SEC_PAT = re.compile(r"^\s*(\d{1,2})\s*(?:\.|\s)\s*([A-Z][A-Za-z0-9 ,:&\-/'’()]{2,70})\s*$")


def load(path):
    return open(os.path.join(ROOT, path), errors="replace").read().replace("\r", "")


def split_sections(text):
    text = text.replace("\f", "\n")
    # drop title-page boilerplate and everything from the References heading on
    refs = [m.start() for m in re.finditer(r"\n\s*(References|REFERENCES|Bibliography)\s*\n", text)]
    if refs:
        cut = [r for r in refs if r > len(text) * 0.4]
        if cut:
            text = text[:cut[0]]
    text = re.sub(r"\n\s*(A|Appendix)\s*\n+\s*(Artifact|Proof|Additional)[^\n]*", "\n", text)
    lines = text.split("\n")
    # find "Introduction" heading start; join "N\nTitle" splits
    heads = []  # (line_idx, num, title)
    i = 0
    expected = 1
    while i < len(lines):
        ln = lines[i].strip()
        m = SEC_PAT.match(ln)
        cand = None
        if m and expected <= int(m.group(1)) <= expected + 2 and len(m.group(2).split()) <= 6 and int(m.group(1)) <= 12 and not re.search(r'\b[A-Z] [A-Z]{2,}\b|\(o\)|\d', m.group(2)):
            cand = (i, int(m.group(1)), m.group(2).strip())
        elif re.fullmatch(r"\d{1,2}", ln) and expected <= int(ln) <= expected + 2:
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and re.fullmatch(r"[A-Z][A-Za-z0-9 ,:&\-/'’()]{2,70}", lines[j].strip()) and j - i < 4:
                cand = (i, int(ln), lines[j].strip())
        if cand and (expected > 1 or "intro" in cand[2].lower()):
            heads.append(cand); expected = cand[1] + 1
        i += 1
    secs = []
    for k, (idx, num, title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = "\n".join(lines[idx + 1:end])
        secs.append({"num": num, "title": title, "text": body, "words": len(body.split())})
    return secs


def canon(title):
    t = title.lower()
    if "introduc" in t: return "Introduction"
    if "related" in t or "prior work" in t: return "Related Work"
    if "conclu" in t or "summary" in t and "future" not in t: return "Conclusion"
    if "evaluat" in t or "experiment" in t or "results" in t or "performance" in t: return "Evaluation"
    if "implement" in t or "prototype" in t: return "Implementation"
    if "background" in t or "motivat" in t or "preliminar" in t or "challenge" in t or "problem" in t or "case for" in t or "observ" in t or "overview of" in t: return "Background/Motivation"
    if "discussion" in t or "limitation" in t or "future" in t or "lessons" in t: return "Discussion/Limitations"
    if "overview" in t or "design" in t or "architecture" in t or "approach" in t or "system" in t or "abstraction" in t: return "Design/Overview"
    return "Other design/technique"

P = {"n_fulltext": len(man)}
rows = []
for m in man:
    text = load(m["text_path"])
    secs = split_sections(text)
    if len(secs) < 4:
        continue
    # trim references / appendix / acknowledgments from conclusion section tail
    body_total = sum(s["words"] for s in secs)
    intro = next((s for s in secs if canon(s["title"]) == "Introduction"), secs[0])
    paras = [p for p in re.split(r"\n\s*\n", intro["text"]) if len(p.split()) > 25]
    sysname = None
    title_head = m["title"].split(":")[0].strip() if ":" in m["title"] else None
    first_pos = None
    if title_head and len(title_head.split()) <= 2:
        pos = intro["text"].find(title_head)
        first_pos = pos / max(1, len(intro["text"])) if pos >= 0 else None
    contrib = bool(re.search(r"(make|makes) the following contributions|contributions (of this paper )?are|this paper makes|in summary,? we|our contributions", intro["text"], re.I))
    bullets = len(re.findall(r"^\s*[•\u2022\-\u25cf\u2023]\s", intro["text"], re.M))
    shares = defaultdict(float)
    for s in secs:
        shares[canon(s["title"])] += s["words"]
    row = {
        "id": m["id"], "year": m["year"], "track": m["track"], "best": m["best_paper"], "n_sections": len(secs),
        "titles": [f'{s["num"]} {s["title"]}' for s in secs],
        "words_total": m["words"], "body_words": body_total,
        "intro_paras": len(paras), "intro_words": intro["words"],
        "intro_has_contrib_list": contrib, "intro_bullets": bullets,
        "sysname_first_pos_in_intro": first_pos,
        "shares": {k: 100 * v / max(1, body_total) for k, v in shares.items()},
        "fig_mentions": len(re.findall(r"\b(Figure|Fig\.)\s*\d+", text)),
        "tab_mentions": len(re.findall(r"\bTable\s*\d+", text)),
        "sec_refs": len(re.findall(r"§\s?\d|\bSection\s+\d|\b§§", text)),
        "we_per_1000": 1000 * len(re.findall(r"\b[Ww]e [a-z]+", text)) / max(1, m["words"]),
        "vague_per_1000": 1000 * len(re.findall(vague, text, re.I)) / max(1, m["words"]),
        "passive_per_1000": 1000 * len(re.findall(r"\b(is|are|was|were|been|be) [a-z]+ed\b", text)) / max(1, m["words"]),
        "first_fig_in_intro": bool(re.search(r"\b(Figure|Fig\.)\s*1\b", intro["text"])),
        "eval_rq": bool(re.search(r"\b(RQ\d|how does|does .* (improve|reduce)|we (seek to )?answer|following questions|key questions|our evaluation (answers|aims))", next((s["text"] for s in secs if canon(s["title"]) == "Evaluation"), ""), re.I)),
        "has_ablation": bool(re.search(r"ablation|breakdown|factor analysis|contribution of each|sensitivity", text, re.I)),
        "has_limitations": bool(re.search(r"limitation", text, re.I)),
        "has_baseline_sota": bool(re.search(r"state-of-the-art|baseline", text, re.I)),
        "lines_of_code": bool(re.search(r"\d[\d,]* (lines of|LoC|LOC)|lines of (code|C|Rust|Python)", text)),
    }
    rows.append(row)

P["n_parsed"] = len(rows)
P["sections_total"] = summ([r["n_sections"] for r in rows])
P["words_total"] = summ([r["words_total"] for r in rows])
P["intro_paragraphs"] = summ([r["intro_paras"] for r in rows])
P["intro_words"] = summ([r["intro_words"] for r in rows])
P["intro_has_contrib_pct"] = pct(sum(r["intro_has_contrib_list"] for r in rows), len(rows))
P["intro_bullets_when_present"] = summ([r["intro_bullets"] for r in rows if r["intro_bullets"] > 0])
P["intro_mentions_fig1_pct"] = pct(sum(r["first_fig_in_intro"] for r in rows), len(rows))
P["sysname_first_pos_in_intro_median"] = q([r["sysname_first_pos_in_intro"] for r in rows if r["sysname_first_pos_in_intro"] is not None], .5)
P["word_share_pct_by_section_type"] = {}
for k in ["Introduction", "Background/Motivation", "Design/Overview", "Other design/technique", "Implementation", "Evaluation", "Related Work", "Discussion/Limitations", "Conclusion"]:
    vals = [r["shares"].get(k, 0.0) for r in rows]
    P["word_share_pct_by_section_type"][k] = summ(vals)
P["fig_mentions"] = summ([r["fig_mentions"] for r in rows])
P["tab_mentions"] = summ([r["tab_mentions"] for r in rows])
P["section_cross_refs"] = summ([r["sec_refs"] for r in rows])
P["we_phrases_per_1000w"] = summ([r["we_per_1000"] for r in rows])
P["vague_words_per_1000w"] = summ([r["vague_per_1000"] for r in rows])
P["passive_per_1000w"] = summ([r["passive_per_1000"] for r in rows])
for k in ["eval_rq", "has_ablation", "has_limitations", "lines_of_code"]:
    P[k + "_pct"] = pct(sum(r[k] for r in rows), len(rows))
P["best_vs_other"] = {}
for k in ["words_total", "intro_paras", "fig_mentions", "sec_refs", "we_per_1000", "vague_per_1000", "n_sections"]:
    P["best_vs_other"][k] = {"best_mean": round(st.mean([r[k] for r in rows if r["best"]] or [0]), 2), "other_mean": round(st.mean([r[k] for r in rows if not r["best"]] or [0]), 2)}
P["top_level_title_words"] = Counter(re.sub(r"^\d+ ", "", t).lower() for r in rows for t in r["titles"]).most_common(40)
# canonical sequence: first-seen order of types
seq = Counter()
for r in rows:
    order = []
    for t in r["titles"]:
        c = canon(re.sub(r"^\d+ ", "", t))
        if c not in order:
            order.append(c)
    seq[" > ".join(order)] += 1
P["section_sequences_top"] = seq.most_common(8)
P["evaluation_section_number_median"] = q([next((int(t.split()[0]) for t in r["titles"] if canon(re.sub(r"^\d+ ", "", t)) == "Evaluation"), 0) for r in rows], .5)

out = {"abstract_title_analysis_346": A, "fulltext_analysis": P, "per_paper_fulltext_rows": rows}
json.dump(out, open(os.path.join(ROOT, "osdi_2022_2026_analysis.json"), "w"), indent=1, ensure_ascii=False)

# ---------- Markdown report ----------
L = ["# OSDI 2022-2026 quantitative writing report", "",
     f"Corpus: {A['count']} technical papers (abstract/title level), {P['n_parsed']} full texts parsed (of {P['n_fulltext']} downloaded).", ""]
def js(d):
    return "```json\n" + json.dumps(d, indent=1, ensure_ascii=False) + "\n```"
L += ["## Abstract & title level (all papers)"]
for k, v in A.items():
    if k in ("best_paper_titles",): continue
    L += [f"### {k}", js(v), ""]
L += ["### best_paper_titles", *[f"- {y} `{i}`: {t}" for y, i, t in A["best_paper_titles"]], ""]
L += ["## Full-text structure & style"]
for k, v in P.items():
    L += [f"### {k}", js(v), ""]
open(os.path.join(ROOT, "OSDI_5_YEAR_QUANT_REPORT.md"), "w").write("\n".join(L))
print("wrote analysis; parsed", len(rows), "of", len(man))
