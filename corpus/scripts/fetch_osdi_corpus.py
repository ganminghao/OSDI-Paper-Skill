#!/usr/bin/env python3
"""Fetch OSDI '22-'26 catalog (all technical papers) and ~60 stratified full-text PDFs.

Stage A: curl technical-sessions pages -> catalog json/jsonl
Stage B: curl PDFs for all Best Papers + stratified sample -> pdftotext
Uses curl + lxml.html + pdftotext only. Plain polite HTTP, no bypassing.
"""
import json, re, subprocess, sys, os, random
from concurrent.futures import ThreadPoolExecutor
import lxml.html

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
YEARS = [22, 23, 24, 25, 26]
PDFTOTEXT = "/opt/homebrew/bin/pdftotext"

TRACK_KW = {
    "ml_llm_systems": r"\bllm|language model|deep learning|\bdnn|neural|machine learning|\bml\b|\bgpu|inference|training|model serving|transformer|kv cache|recommend|\bmoe\b|diffusion|tensor|accelerator|\brl\b|agent",
    "verification_testing_security": r"verif|proof|formal|testing|\bbugs?\b|fuzz|security|privacy|trusted|confidential|enclave|\btee\b|attack|correctness|debug|root caus|crash|checker|sandbox|invariant|silent|vulnerab|byzantine",
    "storage_db": r"storage|file ?system|database|\bdb\b|key-value|\bkv store|transaction|persistent memory|\bssd|flash|\blsm|durab|\bindex|query|\bnvme|log-structured|vector search|\bcache|caching",
    "os_kernel_virt_hw": r"operating system|\bkernel|virtuali|hypervisor|hardware|\bebpf|\bcxl|disaggregat|memory tiering|far memory|isolation|\bdriver|microkernel|\bnic\b|smartnic|\bfpga|\bcpu|scheduler|page table|\bmmu|\bnuma|rdma|\bpcie|device|synchroniz|\bgc\b|garbage collect|managed language",
    "distributed_net_cloud": r"distributed|network|cloud|data ?center|consensus|replicat|\bedge\b|cluster|serverless|microservice|stream|graph|big data|wide-area|\bwan\b|fleet|resource management|autoscal|datacenter|fault toleran|\bfailure",
}


def classify(text):
    t = text.lower()
    scores = {k: len(re.findall(p, t)) for k, p in TRACK_KW.items()}
    best = max(scores.items(), key=lambda kv: (kv[1], -list(TRACK_KW).index(kv[0])))
    return best[0] if best[1] > 0 else "distributed_net_cloud"


def curl_text(url):
    return subprocess.check_output(["curl", "-sL", "--retry", "3", "--max-time", "60", url]).decode("utf-8", errors="replace")


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def stage_a():
    catalog, seen = [], set()
    sessions_seen = {}
    for yy in YEARS:
        url = f"https://www.usenix.org/conference/osdi{yy}/technical-sessions"
        html = curl_text(url)
        open(os.path.join(ROOT, "raw_html", f"osdi{yy}_sessions.html"), "w").write(html)
        doc = lxml.html.fromstring(html)
        for s in doc.xpath('//article[contains(@class, "node-session")]'):
            stitle = norm("".join(s.xpath("./h2//text()")))
            if "keynote" in stitle.lower():
                continue
            for p in s.xpath('.//article[contains(@class, "node-paper")]'):
                hrefs = p.xpath("./h2/a/@href")
                if not hrefs or f"/osdi{yy}/presentation/" not in hrefs[0]:
                    continue
                title = norm("".join(p.xpath("./h2/a//text()")))
                if not title:
                    continue
                slug = hrefs[0].rstrip("/").split("/")[-1]
                pid = f"osdi{yy}-{slug}"
                if pid in seen:
                    continue
                seen.add(pid)
                authors = norm("".join(p.xpath('.//div[contains(@class,"field-name-field-presented-by")]//text()')))
                abstract = norm("".join(p.xpath('.//div[contains(@class,"field-name-field-paper-description-long")]//text()')))
                best = "Best Paper" in lxml.html.tostring(p, encoding="unicode")
                sessions_seen.setdefault(f"20{yy}", set()).add(stitle)
                catalog.append({
                    "id": pid, "year": 2000 + yy, "slug": slug, "title": title, "authors": authors,
                    "session": stitle, "track": classify(stitle + " " + stitle + " " + title + " " + title + " " + abstract), "best_paper": best,
                    "presentation_url": "https://www.usenix.org" + hrefs[0],
                    "abstract": abstract,
                    "pdf_url": f"https://www.usenix.org/system/files/osdi{yy}-{slug}.pdf",
                })
    json.dump(catalog, open(os.path.join(ROOT, "osdi_2022_2026_catalog.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(ROOT, "osdi_2022_2026_catalog.jsonl"), "w") as f:
        for c in catalog:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    json.dump({k: sorted(v) for k, v in sessions_seen.items()}, open(os.path.join(ROOT, "osdi_session_titles.json"), "w"), indent=1)
    return catalog


def select(catalog, n_total=60):
    rnd = random.Random(42)
    best = [c for c in catalog if c["best_paper"]]
    rest = [c for c in catalog if not c["best_paper"] and len(c["abstract"]) > 300]
    rnd.shuffle(rest)
    chosen = list(best)
    # round-robin over (year, track) buckets for stratification
    buckets = {}
    for c in rest:
        buckets.setdefault((c["year"], c["track"]), []).append(c)
    keys = sorted(buckets)
    quota_year = {y: 0 for y in range(2022, 2027)}
    per_year = (n_total + 4) // 5
    for b in best:
        quota_year[b["year"]] += 1
    i = 0
    while len(chosen) < n_total and any(buckets.values()):
        k = keys[i % len(keys)]
        i += 1
        if buckets[k] and quota_year[k[0]] < per_year:
            chosen.append(buckets[k].pop())
            quota_year[k[0]] += 1
        if i > 10000:
            break
    # backups: remaining papers (for substitution)
    backups = [c for lst in buckets.values() for c in lst]
    rnd.shuffle(backups)
    return chosen, backups


def fetch_one(c):
    yy = c["year"] % 100
    try:
        html = curl_text(c["presentation_url"])
        m = re.search(r'<meta name="citation_pdf_url" content="([^"]+)"', html)
        if m:
            c["pdf_url"] = m.group(1)
        d = os.path.join(ROOT, "pdfs", str(c["year"]))
        t = os.path.join(ROOT, "texts", str(c["year"]))
        os.makedirs(d, exist_ok=True); os.makedirs(t, exist_ok=True)
        pdf = os.path.join(d, c["id"] + ".pdf")
        txt = os.path.join(t, c["id"] + ".txt")
        subprocess.check_call(["curl", "-sL", "--fail", "--retry", "3", "--max-time", "120", c["pdf_url"], "-o", pdf])
        subprocess.check_call([PDFTOTEXT, pdf, txt])
        text = open(txt, errors="replace").read()
        if len(text) < 15000:
            return None
        return {"id": c["id"], "year": c["year"], "track": c["track"], "best_paper": c["best_paper"], "title": c["title"],
                "pdf_path": os.path.relpath(pdf, ROOT), "text_path": os.path.relpath(txt, ROOT),
                "pdf_bytes": os.path.getsize(pdf), "words": len(text.split()), "pdf_url": c["pdf_url"]}
    except Exception as e:
        print("FAIL", c["id"], e, file=sys.stderr)
        return None


def stage_b(catalog):
    chosen, backups = select(catalog)
    manifest = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(fetch_one, chosen))
    failed = []
    for c, r in zip(chosen, results):
        if r:
            manifest.append(r)
        else:
            failed.append(c)
    # substitute failures from same year, then any
    for c in failed:
        for b in list(backups):
            if b["year"] == c["year"]:
                backups.remove(b)
                r = fetch_one(b)
                if r:
                    manifest.append(r)
                    break
    json.dump(catalog, open(os.path.join(ROOT, "osdi_2022_2026_catalog.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(manifest, open(os.path.join(ROOT, "selected_fulltext_manifest.json"), "w"), indent=1, ensure_ascii=False)
    return manifest


if __name__ == "__main__":
    cat = stage_a()
    from collections import Counter
    print("catalog:", len(cat), "best:", sum(c["best_paper"] for c in cat))
    print("per year:", sorted(Counter(c["year"] for c in cat).items()))
    print("per track:", sorted(Counter(c["track"] for c in cat).items()))
    print("no-abstract:", sum(1 for c in cat if len(c["abstract"]) < 100))
    if "--catalog-only" in sys.argv:
        sys.exit(0)
    man = stage_b(cat)
    print("fulltexts:", len(man))
    print("per year:", sorted(Counter(m["year"] for m in man).items()))
    print("per track:", sorted(Counter(m["track"] for m in man).items()))
    print("best in fulltext:", sum(m["best_paper"] for m in man))
