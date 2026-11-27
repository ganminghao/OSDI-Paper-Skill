#!/usr/bin/env python3
"""Programmatic grader for iteration-1 of the osdi-paper-writer benchmark.

Writes grading.json (+ timing.json) into each eval-*/<config>/run-1/ directory.
Assertions are the 8 per eval listed in eval_metadata.json; checks are heuristics over the markdown
deliverable (documented inline) so the comparison is objective and reproducible.
"""
import json, os, re, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/iteration-1"
LAUNCH = float(sys.argv[1]) if len(sys.argv) > 1 else None  # epoch seconds when subagents launched

VAGUE = r"\b(very|extremely|highly|significantly|dramatically|novel|revolutionary|obviously|clearly|tremendous(ly)?|massive(ly)?|vastly)\b"
DIARY = r"\b(we (first|then|next|also) (tried|attempted)|initially,? we|at first we)\b"
COMPAR = r"\b(faster|slower|lower latency|higher throughput|more efficient|better|scalable|outperforms?)\b"
NUM = r"\d"


def words(t):
    return len(re.findall(r"\S+", t))


def headings(text):
    return [(m.start(), m.group(2).strip(), len(m.group(1))) for m in re.finditer(r"^(#{1,6})\s+(.*)$", text, re.M)]


def section(text, pat, nxt_levels=True):
    """Text under the first heading matching pat, until next heading of same or higher level."""
    hs = headings(text)
    for i, (pos, title, lvl) in enumerate(hs):
        if lvl == 1:
            continue  # document title, not a section
        if re.search(pat, title, re.I):
            end = len(text)
            for pos2, t2, l2 in hs[i + 1:]:
                if l2 <= lvl:
                    end = pos2
                    break
            line_end = text.find("\n", pos)
            return text[line_end + 1:end]
    return None


def bold_section(text, pat):
    """Fallback: **Abstract** style labels."""
    m = re.search(r"\*\*[^*\n]*(%s)[^*\n]*\*\*[:\s]*\n?(.*?)(?=\n\s*\n\s*\*\*|\n#{1,6}\s|\Z)" % pat, text, re.I | re.S)
    return m.group(2) if m else None


def get_sec(text, pat):
    return section(text, pat) or bold_section(text, pat)


def clean_abstract(ab):
    """Remove labels, trailing notes, rules and [TODO..] placeholders (placeholders are to be replaced, not counted)."""
    ab = re.sub(r"^\s*\**abstract\**:?\s*$", "", ab, flags=re.I | re.M)
    ab = re.sub(r"^\s*\*\(.*\)\*\s*$", "", ab, flags=re.M)
    ab = re.sub(r"^\s*(---|\*\*\*)\s*$", "", ab, flags=re.M)
    ab = re.sub(r"`?\[TODO[^\]]*\]`?", "", ab)
    ab = re.sub(r"^\s*(Word count|\(Word count)[^\n]*$", "", ab, flags=re.I | re.M)
    return ab.strip()


def strip_quotes(t):
    t = re.sub(r"^>.*$", "", t, flags=re.M)
    t = re.sub(r"`[^`\n]*`", "", t)
    t = re.sub(r"[\"“][^\"”\n]{0,300}[\"”]", "", t)
    return t


def titles_candidates(text):
    c = []
    for m in re.finditer(r"^[#>\-*\s\d.]*(?:\*\*)?(?:\w+\s+)?(?:\*\*)?[`\"“]?([A-Z][A-Za-z0-9\-ō]{1,24}): ([^\n*`\"”]{6,140})", text, re.M):
        c.append((m.group(1) + ": " + m.group(2)).strip())
    return c


def check_title(text, must_name=None):
    ts = titles_candidates(text)
    for t in ts:
        if len(t.split()) <= 15 and (must_name is None or must_name.lower() in t.lower() or True):
            return True, f"title candidate: {t}"
    return False, "no 'Name: subtitle' title found"


def numbers(t):
    return re.findall(r"\d+(?:\.\d+)?", t)


def lint_clean(text, start_pat=None):
    body = text
    if start_pat:
        m = re.search(start_pat, text, re.I | re.M)
        if m:
            body = text[m.start():]
    body = strip_quotes(body)
    w = max(1, words(body))
    v = len(re.findall(VAGUE, body, re.I))
    rate = 1000.0 * v / w
    diary = re.findall(DIARY, body, re.I)
    return rate, diary, w


def eval1(text):
    out = []
    ok, ev = check_title(text)
    out.append(("Title has Name: subtitle form and at most 15 words", ok, ev))
    ab = get_sec(text, r"abstract")
    if ab:
        ab_clean = clean_abstract(ab)
        n = words(ab_clean)
        nums = " ".join(numbers(ab_clean))
        okab = 150 <= n <= 230 and "2.1" in ab_clean and "3.4" in ab_clean and re.search(r"\b(however|but|unfortunately|yet|fail|bottleneck|struggle)\b", ab_clean, re.I) is not None
        out.append(("Abstract is 150-230 words, contains a problem pivot and the supplied numbers (2.1x goodput, 3.4x p99 TTFT)", okab, f"{n} words; has2.1={'2.1' in ab_clean}; has3.4={'3.4' in ab_clean}; pivot={bool(re.search(r'however|but|unfortunately|yet|fail|bottleneck|struggle', ab_clean, re.I))}"))
    else:
        out.append(("Abstract is 150-230 words, contains a problem pivot and the supplied numbers (2.1x goodput, 3.4x p99 TTFT)", False, "no abstract section found"))
    low = text.lower()
    out.append(("States an explicit two-axis tension", bool(re.search(r"tension", low)) and bool(re.search(r"(but not both|or .{3,60} but not|trade-?off|dilemma|not both|vs\.?)", low)), f"'tension' count={low.count('tension')}"))
    s = low.count("strawman")
    fails = len(re.findall(r"\bfail|breaks?\b|insufficient|does not|cannot|can't|falls short|wastes?", low))
    out.append(("Rejects at least two strawmen on mechanistic grounds (not as a chronology)", s >= 2 and fails >= 3 and not re.search(DIARY, low), f"'strawman' count={s}; rejection words={fails}; diary={bool(re.search(DIARY, low))}"))
    ins = low.count("insight")
    named = re.findall(r"(?:\*\*|`)([A-Z][A-Za-z\- ]{3,40})(?:\*\*|`)[^\n]{0,40}(?:insight|abstraction)|insight[^\n]{0,12}\d?[:\-–]\s*(?:\*\*)?([A-Z][A-Za-z\- ]{3,40})", text)
    out.append(("Names 1-3 key insights or abstractions", ins >= 3 and (len(named) >= 1 or bool(re.search(r"insight\s*\d|named", low))), f"'insight' count={ins}; named-pattern hits={len(named)}"))
    intro = get_sec(text, r"introduction")
    if intro:
        paras = [p for p in re.split(r"\n\s*\n", intro) if words(p) > 30 and not re.match(r"\s*([-*]\s|\||\d+[.)]\s)", p)]
        contrib = re.search(r"contribution", intro, re.I) is not None
        out.append(("Introduction has 4-7 substantive paragraphs and ends with an explicit contributions list", 4 <= len(paras) <= 7 and contrib, f"{len(paras)} substantive paragraphs; contributions mentioned={contrib}"))
    else:
        out.append(("Introduction has 4-7 substantive paragraphs and ends with an explicit contributions list", False, "no introduction section found"))
    ev_sec = get_sec(text, r"evaluation") or text
    rqs = len(set(re.findall(r"\bRQ\s?\d", ev_sec)))
    flagged = bool(re.search(r"(no ablations?|ablations? (are|is) (not|missing|yet)|TODO|not yet (run|available|measured)|yet to (run|be)|must be run|to be (run|measured)|placeholder|missing ablation|pending)", text, re.I))
    out.append(("Evaluation plan has numbered RQs, baselines, workloads, metrics, and explicitly flags the missing ablations without fabricating numbers", rqs >= 3 and "baseline" in ev_sec.lower() and "workload" in low and "metric" in low and flagged, f"RQs={rqs}; baseline={'baseline' in ev_sec.lower()}; flagged_missing={flagged}"))
    rate, diary, w = lint_clean(text)
    out.append(("Clean prose: intensifiers at most 1.5 per 1000 words and no diary-style narration", rate <= 1.5 and not diary, f"intensifiers/1000w={rate:.2f} over {w} words; diary hits={len(diary)}"))
    return out


ALLOWED = {"10", "4", "62", "1.18", "1.4", "8", "20", "25", "11", "1", "99", "3", "2", "14", "18", "0.62"}


def eval2(text):
    out = []
    m = re.search(r"^#{2,6}\s+.*(abstract|rewrit).*$", text, re.I | re.M)
    pre = text[: m.start()] if m else text[: int(len(text) * 0.35)]
    flaws = [l for l in pre.splitlines() if re.match(r"\s*([-*]|\d+[.)])\s+\S", l) or l.strip().startswith("|")]
    out.append(("Gives an explicit diagnosis naming at least 4 concrete flaws of the input draft", len(flaws) >= 4 and re.search(r"diagnos|why .*not pass|problems|weakness|flaw", pre, re.I) is not None, f"{len(flaws)} list/table lines before the rewrite"))
    ok, ev = check_title(text)
    out.append(("Rewritten title has Name: subtitle form", ok, ev))
    ab = get_sec(text, r"abstract")
    if ab:
        ab_clean = clean_abstract(ab)
        n = words(ab_clean)
        nums = set(numbers(ab_clean))
        bad = sorted(x for x in nums if x not in ALLOWED)
        out.append(("Rewritten abstract is 150-230 words and uses only supplied numbers (no invented results)", 150 <= n <= 230 and not bad, f"{n} words; numbers not in supplied facts: {bad}"))
    else:
        out.append(("Rewritten abstract is 150-230 words and uses only supplied numbers (no invented results)", False, "no abstract section found"))
    intro = get_sec(text, r"introduction") or ""
    il = intro.lower()
    tension = ("repair" in il and ("storage overhead" in il or "space" in il or "overhead" in il) and "replication" in il and ("reed-solomon" in il or "rs(" in il))
    out.append(("States the storage-overhead vs repair-bandwidth tension and rejects replication and Reed-Solomon analytically", tension, f"intro mentions repair/overhead/replication/RS={tension}"))
    contribs = len(re.findall(r"^\s*([-*]|\d+[.)])\s+.{20,}", intro[intro.lower().rfind("contribution"):] if "contribution" in il else "", re.M))
    out.append(("Names a key insight and gives 3-4 testable contributions in the introduction", "insight" in il and 3 <= contribs <= 5, f"'insight' in intro={'insight' in il}; contribution bullets={contribs}"))
    mot = get_sec(text, r"motivation|background")
    ml = (mot or "").lower()
    chal = len(re.findall(r"(challenge|goal)\s*\d|\b(C|G|DG)\d\b|^\s*\d+[.)]\s+\*\*", mot or "", re.I | re.M)) + len(re.findall(r"(challenge|goal|design goal)s?", ml)) // 3
    out.append(("Background+Motivation is built around the 10x repair-traffic measurement and ends with numbered design challenges or goals", mot is not None and bool(re.search(r"10\s?(x|×)|ten times", ml)) and chal >= 2, f"motivation section found={mot is not None}; mentions 10x={bool(re.search(r'10\s?(x|×)|ten times', ml))}; challenge markers={chal}"))
    refs = len(re.findall(r"§\s?\d|Section\s+\d|Figure\s+\d|Fig\.\s*\d|Table\s+\d", text))
    out.append(("Uses section/figure cross-references", refs >= 5, f"{refs} cross-references"))
    rate, diary, w = lint_clean(text, r"^#{2,6}\s+.*(abstract|rewrit).*$")
    # unquantified comparative sentences in rewritten part
    body = strip_quotes(text[m.start():] if m else text)
    sents = re.split(r"(?<=[.!?])\s+", body)
    uq = [s for s in sents if re.search(COMPAR, s, re.I) and not re.search(NUM, s) and not re.search(r"§|Figure|Table", s) and len(s.split()) > 6 and not s.lstrip().startswith(("#", "|"))]
    out.append(("Clean prose: intensifiers at most 1.5 per 1000 words, no diary narration, no unquantified comparative claims", rate <= 1.5 and not diary and len(uq) <= 2, f"intensifiers/1000w={rate:.2f}; diary hits={len(diary)}; unquantified comparatives={len(uq)}"))
    return out


def grade_run(evalname, cfg, fn):
    d = f"{ROOT}/{evalname}/{cfg}/run-1"
    p = f"{d}/outputs/output.md"
    meta = json.load(open(f"{ROOT}/{evalname}/eval_metadata.json"))
    if not os.path.exists(p):
        exps = [{"text": a, "passed": False, "evidence": "output.md missing"} for a in meta["assertions"]]
        text = ""
    else:
        text = open(p, encoding="utf-8", errors="replace").read()
        exps = [{"text": t, "passed": bool(ok), "evidence": ev} for t, ok, ev in fn(text)]
    passed = sum(e["passed"] for e in exps)
    total = len(exps)
    dur = round(os.path.getmtime(p) - LAUNCH, 1) if (LAUNCH and os.path.exists(p)) else 0.0
    grading = {
        "expectations": exps,
        "summary": {"passed": passed, "failed": total - passed, "total": total, "pass_rate": round(passed / total, 3) if total else 0.0},
        "execution_metrics": {"output_chars": len(text), "output_words": words(text), "total_tool_calls": 0, "errors_encountered": 0},
        "timing": {"total_duration_seconds": dur},
    }
    json.dump(grading, open(f"{d}/grading.json", "w"), indent=1)
    json.dump({"total_tokens": 0, "duration_ms": int(dur * 1000), "total_duration_seconds": dur, "note": "tokens not captured by orchestrator; duration approximated from output file mtime minus launch time"}, open(f"{d}/timing.json", "w"), indent=1)
    return passed, total


if __name__ == "__main__":
    for evalname, fn in [("eval-1-idea-to-paper", eval1), ("eval-2-draft-to-osdi", eval2)]:
        for cfg in ["with_skill", "without_skill"]:
            print(evalname, cfg, grade_run(evalname, cfg, fn))
