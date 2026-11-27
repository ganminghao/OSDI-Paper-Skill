#!/usr/bin/env python3
"""Search the bundled OSDI '22-'26 catalog (346 papers) and optionally fetch a paper's full text.

Examples:
  search_osdi_corpus.py --query "kv cache|prefill" --year 2025 --limit 5
  search_osdi_corpus.py --best-papers
  search_osdi_corpus.py --track verification_testing_security --show-abstract --limit 3
  search_osdi_corpus.py --fetch-fulltext osdi25-zhang-tony --out /tmp/osdi_texts

Tracks: ml_llm_systems, os_kernel_virt_hw, storage_db, distributed_net_cloud,
        verification_testing_security  (heuristic labels from session title + abstract keywords).
Pure Python stdlib; full-text fetch needs curl and pdftotext (or pypdf as fallback).
"""
import argparse, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(HERE, "..", "references", "osdi_2022_2026_catalog_compact.jsonl")


def load():
    with open(CATALOG, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def fetch_fulltext(paper, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    pdf = os.path.join(out_dir, paper["id"] + ".pdf")
    txt = os.path.join(out_dir, paper["id"] + ".txt")
    subprocess.check_call(["curl", "-sL", "--fail", "--retry", "3", "--max-time", "120", paper["pdf_url"], "-o", pdf])
    if shutil.which("pdftotext"):
        subprocess.check_call(["pdftotext", pdf, txt])
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("Need pdftotext (poppler) or pypdf to extract text. PDF saved at " + pdf)
        with open(txt, "w", encoding="utf-8") as f:
            for page in PdfReader(pdf).pages:
                f.write((page.extract_text() or "") + "\n\f\n")
    return txt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", "-q", help="regex (case-insensitive) matched against title+abstract+session")
    ap.add_argument("--year", type=int, action="append", help="2022..2026 (repeatable)")
    ap.add_argument("--track")
    ap.add_argument("--best-papers", action="store_true", help="only Jay Lepreau Best Paper winners")
    ap.add_argument("--limit", type=int, default=15)
    ap.add_argument("--show-abstract", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fetch-fulltext", metavar="PAPER_ID", help="download PDF + extract text for this id")
    ap.add_argument("--out", default="osdi_texts", help="output dir for --fetch-fulltext")
    a = ap.parse_args()

    papers = load()
    if a.fetch_fulltext:
        hit = [p for p in papers if p["id"] == a.fetch_fulltext]
        if not hit:
            sys.exit("unknown paper id: " + a.fetch_fulltext)
        print(fetch_fulltext(hit[0], a.out))
        return
    rx = re.compile(a.query, re.I) if a.query else None
    out = []
    for p in papers:
        if a.year and p["year"] not in a.year:
            continue
        if a.track and p["track"] != a.track:
            continue
        if a.best_papers and not p["best_paper"]:
            continue
        if rx and not rx.search(" ".join([p["title"], p["abstract"], p["session"]])):
            continue
        out.append(p)
    out = out[: a.limit] if not a.best_papers else out
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    for p in out:
        star = " [BEST PAPER]" if p["best_paper"] else ""
        print(f'{p["id"]} ({p["year"]}, {p["track"]}){star}\n  {p["title"]}\n  {p["pdf_url"]}')
        if a.show_abstract:
            print("  " + p["abstract"])
    print(f"-- {len(out)} result(s)", file=sys.stderr)


if __name__ == "__main__":
    main()
