#!/usr/bin/env python3
"""Lint a Markdown or LaTeX systems-paper draft against OSDI '22-'26 corpus norms.

Usage: lint_osdi_draft.py DRAFT.(md|tex|txt) [--json]

Checks (heuristic, meant to point the author at weak spots - not a verdict):
  abstract length/numbers, title shape, section balance, intensifiers, unquantified
  comparative claims, wall-of-text paragraphs, passive-voice density, cross-reference and
  figure/table grounding, contribution list, evaluation questions, limitations present.
Pure Python stdlib. Exit code is 0 unless the file cannot be read.
"""
import json, re, sys

# Norms measured on OSDI '22-'26 (346 abstracts, 56 parsed full texts).
NORMS = {
    "abstract_words": (150, 230),            # median 188, p25 158, p75 216
    "title_colon_pct": 77,
    "intro_share_pct": (8, 14),              # median ~11
    "vague_per_1000": 1.5,                   # corpus ~0.75 per 1000 words
    "we_per_1000": (4, 9),                   # corpus median ~6
    "fig_mentions_full_paper_min": 20,       # corpus median ~39
    "paragraph_max_words": 220,
}
VAGUE = r"\b(very|extremely|highly|significantly|dramatically|novel|revolutionary|obviously|clearly|tremendous(ly)?|massive(ly)?|vastly|world-class|cutting-edge)\b"
COMPARATIVE = r"\b(faster|slower|lower latency|higher throughput|more efficient|better|scalable|efficient|outperforms?|improves?|reduces?|speeds? up)\b"
NUMBER = r"\d+(\.\d+)?\s?(x|×|%|ms|us|µs|s|GB|MB|KB|TB|Gbps|Mbps|ops|req|k|M)\b|\d+(\.\d+)?\s?(x|×|%)|orders? of magnitude|\b\d{2,}\b"
REF = r"§\s?\d|\\S\s?\d|Section\s+\d|\\ref\{|Figure\s+\d|Fig\.\s*\d|Table\s+\d|\\autoref|\\cref|\\S~"
PASSIVE = r"\b(is|are|was|were|been|being|be) [a-z]+ed\b"


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\\])", t) if s.strip()]


def strip_tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(cite[a-z]*|label|vspace|noindent)\*?(\[[^\]]*\])?\{[^}]*\}", "", t)
    return t


def split_sections(text, is_tex):
    pat = (r"^\\(section|subsection)\*?\{([^}]*)\}" if is_tex else r"^(#{1,3})\s+(.*)$")
    marks = [(m.start(), m.end(), (m.group(2) if is_tex else m.group(2)).strip(), m.group(1) if is_tex else str(len(m.group(1))))
             for m in re.finditer(pat, text, re.M)]
    secs, pre = [], text[: marks[0][0]] if marks else text
    for i, (s, e, title, lvl) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        secs.append({"title": title, "level": lvl, "text": text[e:end]})
    return pre, secs


def top_level(secs, is_tex):
    top = "section" if is_tex else None
    if is_tex:
        return [s for s in secs if s["level"] == "section"]
    lv = min((s["level"] for s in secs), default="1")
    # in md the doc title is often '#', sections '##'
    levels = sorted({s["level"] for s in secs})
    chosen = levels[1] if len(levels) > 1 and sum(s["level"] == levels[0] for s in secs) == 1 else levels[0] if levels else "1"
    return [s for s in secs if s["level"] == chosen]


def find(secs, *kws):
    for s in secs:
        if any(k in s["title"].lower() for k in kws):
            return s
    return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    as_json = "--json" in sys.argv
    raw = open(path, encoding="utf-8", errors="replace").read()
    is_tex = path.endswith(".tex") or "\\begin{document}" in raw
    text = strip_tex(raw) if is_tex else raw
    issues, stats = [], {}

    def flag(sev, msg):
        issues.append({"severity": sev, "message": msg})

    # abstract
    abstract = None
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if m:
        abstract = m.group(1)
    else:
        m = re.search(r"^#{1,3}\s*abstract\s*$(.*?)(?=^#{1,3}\s)", text, re.S | re.M | re.I)
        if m:
            abstract = m.group(1)
        else:
            m = re.search(r"^\**abstract\**[:.]?\s*(.*?)(?:\n\s*\n)", text, re.S | re.M | re.I)
            abstract = m.group(1) if m else None
    if abstract:
        w = len(abstract.split())
        stats["abstract_words"] = w
        lo, hi = NORMS["abstract_words"]
        if w < lo: flag("warn", f"Abstract is {w} words; OSDI median is ~188 (IQR 158-216). Likely missing a move (problem/insight/design/results).")
        if w > hi: flag("warn", f"Abstract is {w} words; OSDI p75 is ~216. Cut background and implementation detail.")
        if not re.search(NUMBER, abstract): flag("high", "Abstract has no quantitative result. 80% of OSDI abstracts carry numbers (speedups, scale, bugs found).")
        if not re.search(r"\b(however|but|unfortunately|yet|fail|struggle|bottleneck|challenge|limit)", abstract, re.I): flag("warn", "Abstract shows no tension/pivot word (however/but/bottleneck/...). 85% of OSDI abstracts pivot from stakes to a problem.")
        if not re.search(r"\b(we (present|propose|design|introduce|build|show|develop)|key insight|insight|observation|observe)", abstract, re.I): flag("warn", "Abstract never states what 'we' do/insight; reviewers skim for it.")
    else:
        flag("high", "No abstract found (looked for \\begin{abstract}, '# Abstract', 'Abstract:').")

    # title
    mt = re.search(r"\\title\{([^}]*)\}", text)
    if not mt:
        first = next((l for l in text.splitlines() if l.strip()), "")
        mt = re.match(r"^#\s+(?!(abstract|introduction|design|evaluation|background)\b)(.*)$", first, re.I)
        if mt:
            class _M:  # normalise group(1)
                def __init__(self, g): self.g = g
                def group(self, i): return self.g
            mt = _M(mt.group(2))
    if mt:
        title = mt.group(1).strip()
        stats["title"] = title
        if ":" not in title: flag("info", "Title has no 'Name: subtitle' shape; 77% of OSDI '22-'26 titles use it. Fine if intentional.")
        if len(title.split()) > 16: flag("warn", "Title longer than 16 words; OSDI mean is ~9.")

    pre, secs = split_sections(text, is_tex)
    tops = top_level(secs, is_tex)
    total_words = sum(len(s["text"].split()) for s in tops) or len(text.split())
    stats["sections"] = [(s["title"], len(s["text"].split())) for s in tops]
    intro = find(tops, "introduction")
    if not intro and tops:
        flag("warn", "No 'Introduction' section found.")
    if intro:
        iw = len(intro["text"].split())
        share = 100 * iw / max(1, total_words)
        stats["intro_share_pct"] = round(share, 1)
        lo, hi = NORMS["intro_share_pct"]
        if total_words > 3000 and share > hi + 6: flag("warn", f"Introduction is {share:.0f}% of the draft; OSDI median is ~11%.")
        paras = [p for p in re.split(r"\n\s*\n", intro["text"]) if len(p.split()) > 20]
        stats["intro_paragraphs"] = len(paras)
        if len(paras) < 4: flag("warn", f"Introduction has {len(paras)} substantive paragraphs; OSDI median is 4-5 dense ones (stakes, wall, insight, system, results+contributions).")
        if not re.search(r"contribution|in summary|this paper (makes|presents)|we make", intro["text"], re.I): flag("warn", "Intro has no explicit contributions/summary paragraph or list.")
        if not re.search(NUMBER, intro["text"]): flag("high", "Introduction contains no headline numbers; state the main result before the roadmap.")
    for name, kws in [("Evaluation", ("evaluat", "experiment")), ("Motivation/Background", ("background", "motivat")), ("Related Work", ("related",)), ("Limitations/Discussion", ("limitation", "discussion"))]:
        if tops and not find(tops, *kws):
            flag("info" if name != "Evaluation" else "warn", f"No '{name}' section found.")
    ev = find(tops, "evaluat", "experiment")
    if ev:
        if not re.search(r"RQ\d|how does|does [\w\- ]+ (improve|reduce|scale|help)|we (seek to )?answer|following questions|key questions|our evaluation (answers|aims)", ev["text"], re.I):
            flag("warn", "Evaluation never states its questions (RQ1..., 'we answer the following questions'). Only about 29% by strict phrase match, and a majority when numbered findings count; the Best Papers make it explicit.")
        if not re.search(r"baseline|state-of-the-art|compare", ev["text"], re.I): flag("high", "Evaluation names no baselines/comparisons.")
        if not re.search(r"ablat|breakdown|factor|sensitiv|overhead", ev["text"], re.I): flag("warn", "Evaluation has no ablation/breakdown/sensitivity/overhead analysis.")
        if not re.search(r"testbed|machine|server|GPU|CPU|cluster|hardware|setup", ev["text"], re.I): flag("warn", "Evaluation does not describe its testbed/setup.")

    # prose-level
    words = len(text.split())
    stats["words"] = words
    v = re.findall(VAGUE, text, re.I)
    stats["intensifiers_per_1000w"] = round(1000 * len(v) / max(1, words), 2)
    if stats["intensifiers_per_1000w"] > NORMS["vague_per_1000"]:
        flag("warn", f"Intensifiers/vague adjectives ({len(v)}: {sorted(set(x[0] if isinstance(x, tuple) else x for x in v))[:6]}...) - replace with numbers or delete.")
    vague_sents = [s.strip().replace("\n", " ")[:160] for s in sentences(text) if re.search(COMPARATIVE, s, re.I) and not re.search(NUMBER, s) and not re.search(REF, s) and len(s.split()) > 6]
    stats["unquantified_comparative_sentences"] = len(vague_sents)
    if vague_sents:
        flag("warn", f"{len(vague_sents)} comparative/performance claims with no number or figure pointer. First few: " + " | ".join(vague_sents[:3]))
    long_paras = [len(p.split()) for p in re.split(r"\n\s*\n", text) if len(p.split()) > NORMS["paragraph_max_words"] and not p.lstrip().startswith(("|", "```", "\\begin"))]
    stats["wall_of_text_paragraphs"] = len(long_paras)
    if long_paras: flag("info", f"{len(long_paras)} paragraph(s) over {NORMS['paragraph_max_words']} words (largest {max(long_paras)}). Check each has one claim-led topic sentence.")
    pas = len(re.findall(PASSIVE, text))
    stats["passive_per_1000w"] = round(1000 * pas / max(1, words), 2)
    we = len(re.findall(r"\b[Ww]e [a-z]+", text))
    stats["we_phrases_per_1000w"] = round(1000 * we / max(1, words), 2)
    if words > 800 and we == 0 and not re.search(r"\\sys|\\textsc", text): flag("info", "No 'we <verb>' constructions; OSDI prose names the actor (we/the system) with precise verbs.")
    refs = len(re.findall(REF, text))
    stats["xrefs_and_float_mentions"] = refs
    if words > 2500 and refs < 8: flag("warn", f"Only {refs} section/figure/table references; OSDI papers average >60 (median ~24 section refs + ~39 figure mentions). Tie claims to evidence.")
    if re.search(r"\b(novel|first)\b", text, re.I) and len(re.findall(r"\bnovel\b", text, re.I)) > 3: flag("info", "'novel' used more than 3 times; reviewers discount the word - show the difference from prior work instead.")
    if not re.search(r"limitation|does not (support|handle)|we leave|future work|assum", text, re.I): flag("warn", "No limitations/assumptions language found. The Best Papers state their assumptions and limits explicitly.")
    diary = re.findall(r"\b(we (first|then|next|also) (tried|attempted)|initially,? we|at first we)\b", text, re.I)
    if diary: flag("info", "Diary-style narration ('we first tried...') detected; present the strawman as an analysis of why a design fails, not a chronology.")

    order = {"high": 0, "warn": 1, "info": 2}
    issues.sort(key=lambda i: order[i["severity"]])
    report = {"file": path, "stats": stats, "issues": issues, "norms": NORMS}
    if as_json:
        print(json.dumps(report, indent=1, ensure_ascii=False))
    else:
        print(f"# OSDI draft lint: {path}\n")
        for k, val in stats.items():
            print(f"- {k}: {val}")
        print("\n## Issues")
        if not issues: print("(none found by heuristics)")
        for i in issues:
            print(f"- [{i['severity'].upper()}] {i['message']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
