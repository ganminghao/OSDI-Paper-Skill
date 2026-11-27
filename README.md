# OSDI-Paper-Skill

A reusable agent skill, `osdi-paper-writer`, that helps write, restructure and red-team USENIX OSDI-caliber systems papers from a raw idea or an existing draft. It was built with Anthropic's `skill-creator` after studying five years of OSDI papers (2022–2026).

## What is here

| Path | What |
|---|---|
| `.agents/skills/osdi-paper-writer/` | **The skill.** `SKILL.md` + `references/` + `scripts/` + `assets/` + `evals/` |
| `.agents/skills/skill-creator/` | Anthropic's `skill-creator` (18 files), downloaded unmodified from `anthropics/claude-plugins-official` (`plugins/skill-creator/skills/skill-creator`) |
| `skills/`, `.claude/skills/` | Symlinks to both skills, so Antigravity and Claude Code discover them |
| `dist/osdi-paper-writer.skill` | Packaged skill (zip; `evals/` excluded) |
| `corpus/` | The OSDI study: catalog, full-text PDFs/texts, analysis scripts, reports |
| `eval-workspace/iteration-1/` | A/B benchmark (with skill vs. without), `benchmark.md`, `review.html` |

## The OSDI study (how the skill was learned)

- **Catalog (all papers):** 346 technical papers from OSDI '22 (49), '23 (55), '24 (53), '25 (53), '26 (136), scraped with `curl` from `usenix.org/conference/osdiYY/technical-sessions`: title, session, abstract, Best Paper flag (12 winners). `corpus/osdi_2022_2026_catalog.json[l]`.
- **Full texts:** 64 PDFs downloaded with `curl` and converted with `pdftotext` (all 12 Best Papers, 48 stratified by year/track, plus 4 LLM-serving papers added later). `corpus/pdfs/`, `corpus/texts/`, `corpus/selected_fulltext_manifest.json` (the manifest lists the original 60).
- **Quantitative analysis:** `corpus/scripts/analyze_osdi_corpus.py` → `corpus/OSDI_5_YEAR_QUANT_REPORT.md`, `corpus/osdi_2022_2026_analysis.json`. Abstract/title stats cover all 346; section stats come from 56 parsed full texts and are heuristic.
- **Qualitative reads:** five parallel readers (Best Papers; ML/LLM; OS/kernel/hardware; storage/DB + distributed/cloud; verification/testing/security) read abstracts, introductions, motivation, overviews, evaluation openings and limitations.

### What OSDI papers do (short version)
- **Titles:** `Name: subtitle` in 77% (84% in 2026), ~9 words. **Abstracts:** median 188 words, 80% contain numbers, 85% pivot from stakes to a problem.
- **Idea development:** mismatch ("designed for X, world is now Y") → two-axis tension → measured hook on page 1–2 → prior work fails for a *mechanistic* reason → a short, **named** insight (often an asymmetry/invariant/restriction) → challenges, each answered by one mechanism → evaluation questions that test exactly those claims.
- **Best Papers (12):** all frame a mismatch, show a concrete artifact before the abstraction (real bug, trace, shell snippet), name their abstractions (working-set alignment, Provenance Invariants, semisolates, ...), turn restrictions into design principles, state limits specifically, and are honest in evaluation (bugs found in their own spec, regimes where they lose).
- **Prose:** claim-led paragraphs, `we` + precise verbs, ~0.7 intensifiers per 1,000 words in the body, ~22 section references and ~39 figure mentions per paper, ranges instead of single averages.
- **Sentence-level flow** (measured on ~29,600 sentences in 64 full texts): sentences are chained by content, with `This/These/Such + noun` (~30 per paper) and `To + verb` (~14 per paper) openers, real contrast/consequence markers (`However` ~10, `Hence/Thus/Consequently` ~8 per paper) and `First/Second/Third` for parallel mechanisms. `Moreover/Furthermore` combined are ~8x rarer and `First and foremost` / `Needless to say` never appear. The skill encodes this as four cohesion laws and six sentence-by-sentence paragraph templates.
- Details: `.agents/skills/osdi-paper-writer/references/` (`corpus-insights-2022-2026.md`, `track-playbooks.md`, `idea-development-playbook.md`, `section-by-section-blueprint.md`, `writing-style-and-prose.md`, `paragraph-flow-and-cohesion.md`).

## Using the skill

Tell the agent things like:
- "Here is my idea and rough numbers: ... Turn it into an OSDI paper blueprint, abstract and intro."
- "Here is my draft intro/abstract (paste or path). Diagnose it like a PC member and rewrite it."
- "Red-team this draft and give me a PC-style review."
The skill triggers on OSDI / systems-paper / abstract-intro rewrite / evaluation-plan requests. It never invents numbers: missing evidence becomes `[TODO-EXP: ...]` / `[TODO-FACT: ...]`.

Helper scripts (stdlib Python; `curl`/`pdftotext` only for full-text fetch):
```bash
S=.agents/skills/osdi-paper-writer/scripts
python3 $S/search_osdi_corpus.py --best-papers
python3 $S/search_osdi_corpus.py -q "kv cache|prefill" --year 2024 --show-abstract --limit 5
python3 $S/search_osdi_corpus.py --fetch-fulltext osdi24-zhong-yinmin --out /tmp/osdi
python3 $S/lint_osdi_draft.py my_draft.tex        # or .md; add --json for machine output
```
Install elsewhere: copy `.agents/skills/osdi-paper-writer/` into `~/.gemini/config/skills/` (global) or unzip `dist/osdi-paper-writer.skill` into a `skills/` directory.

## Evaluation (iteration 1)

Two prompts (idea → paper; rough draft → OSDI rewrite), each run once with the skill and once without (same model), graded with 8 programmatic assertions each (`eval-workspace/grade_iteration.py`, aggregated with the upstream `aggregate_benchmark.py`, viewer in `eval-workspace/iteration-1/review.html`).

| | with skill | without skill |
|---|---|---|
| eval-1 idea → paper | 8/8 | 5/8 |
| eval-2 draft → OSDI rewrite | 8/8 | 6/8 |
| **mean pass rate** | **100%** | **68.8%** |

Caveats, stated plainly: n = 2 prompts × 1 run; assertions are heuristic regexes written by the same author as the skill; the grader's section parser was fixed once after a first pass (bugs that mis-parsed *both* configurations, e.g. treating the document title as a section) and the results above are after that fix; token counts were not captured (`timing.json` durations are approximate). Qualitatively, the with-skill runs flagged a near-duplicate paper (Strata, OSDI '26) found via the corpus search, kept strictly to supplied facts with TODO tags, and used the blueprint structure; the baseline runs were also competent but longer and less structured. Read `review.html` and judge for yourself, then iterate.

## Rebuilding the corpus
```bash
python3 corpus/scripts/fetch_osdi_corpus.py   # catalog + 60 PDFs (needs curl, pdftotext, lxml)
python3 corpus/scripts/analyze_osdi_corpus.py
```
Skill validation/packaging used `skill-creator`'s scripts; they need PyYAML, which was not installed here, so a tiny stdlib shim was used (kept outside the repo) and upstream files were left untouched.

## Limits
Study depth: design middles and proofs were only skimmed; track labels are keyword heuristics; the in-depth LLM-serving sample is small (4 papers). OSDI rules (page limit, anonymity, artifact evaluation) change yearly: check the current CFP.
