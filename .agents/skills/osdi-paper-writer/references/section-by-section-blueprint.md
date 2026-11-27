# Section-by-section blueprint for an OSDI paper

Table of contents
1. Global budget and norms
2. Title and system name
3. Abstract (five moves)
4. §1 Introduction (paragraph choreography)
5. §2 Background and Motivation
6. §3 Overview
7. §4 Design
8. §5 Implementation
9. §6 Evaluation
10. §7 Discussion, Limitations, Related Work; §8 Conclusion
11. Figures and tables
12. Pre-submission audit

Norms below come from 346 abstracts and 56 parsed full texts (OSDI '22–'26). They are medians and interquartile ranges, not rules; break one only on purpose. Page limit: check the current CFP (recent OSDIs allowed 12 pages of technical content plus references).

## 1. Global budget and norms
- Intro ≈ 10–12% of the paper (≈1,050–1,470 words). Evaluation ≈ a quarter of technical content. Related work 3–5%.
- Cross-referencing is dense: a median paper has ~22 section references, ~39 figure mentions, ~8 table mentions.
- Sections typically: Introduction, Background and Motivation, Overview/Design (3–4 sections named for the system's components), Implementation (sometimes folded in), Evaluation, Discussion/Limitations, Related Work, Conclusion. Median 7 top-level sections.
- Voice: "we" + precise verb (~6 per 1,000 words); few intensifiers in the body (~0.7 per 1,000 words).

## 2. Title and system name
- `Name: subtitle` in ~77% (84% in 2026); ~9 words; one-word name in ~80% of those.
- Subtitle states what the system does or enables and, when it adds information, the setting or scale: "A Streaming Interface for NIC-Application Communication"; "Preventing Tiny Performance Regressions at Hyperscale through Pre-Production Testing"; "In-Kernel Storage Functions with eBPF".
- Forms: noun phrase (~53%), gerund (~25%), "A/An ..." (~20%). Avoid questions and "Towards" unless the work is truly preliminary.
- The name should be pronounceable, searchable and not already a famous system. Use `\sys` macro until the name is fixed.
- No-colon titles work when a verb phrase is clear ("Controlling Opaque-Component Effects with Semisolates and Try").

## 3. Abstract (five moves, 150–230 words, ~8 sentences)
Median 188 words (IQR 158–216). Best Papers median ~180.
1. **Stakes/context (1–2 sentences).** A trend or workload with a measurable feature, not "X is important".
2. **Wall (1–2).** Why today's approach fails, with the mechanism. Use a pivot (however/unfortunately/but); 85% of OSDI abstracts do.
3. **Insight (1).** The named observation or abstraction ("The key insight is ...").
4. **System (1–2).** What X is, how it works in one sentence, what it requires.
5. **Results (2).** Implementation context, headline numbers versus the strongest baseline, and, if true, deployment/open source. 80% of abstracts contain a number and 60% have one in the last sentence.
Checks: no sentence is only a roadmap; every claim in the abstract appears in the intro and is evaluated; avoid "novel", "significantly", "highly", "very" (they appear in ~25–30% of abstracts but add nothing).

## 4. §1 Introduction (≈1,100–1,450 words, 5–7 dense paragraphs)
Choreography that fits the Best Papers and the corpus norm:
- **P1 Stakes and trend.** Workload or hardware trend with numbers and 2–4 citations. End on the thing the community relies on (the legacy design).
- **P2 The wall.** The assumption baked into the legacy design and the measured consequence. Often Figure 1 or Table 1 (referenced in the intro in ~54% of sampled papers). Use named problems ("Problem 1/2", "three problems") so the rest of the paper can refer to them.
- **P3 Why prior work and the obvious fixes fail.** One mechanism per prior approach; kill the strawmen. Compare in a compact table if there are more than three.
- **P4 Key insight(s).** One to three, stated as observations; name the abstraction; say how it was validated ("we confirmed with a 24-hour measurement...").
- **P5 System overview and challenges.** What X is; the 2–4 technical challenges; one-sentence mechanism per challenge; point to sections. Admit what is simple and what is hard.
- **P6 Results and contributions.** Implementation base (system, LoC), headline results as ranges versus named baselines, deployment or artifact availability; then 3–4 contribution bullets mixing concept, artifact and evidence ("first" only when defensible).
- Optional last sentence: a roadmap (not a full paragraph).
Rules: every number in the intro is evaluated later; the intro must stand alone for a reviewer who stops after page 2; mention the strongest baseline by name.

## 5. §2 Background and Motivation
- **Background (short):** only definitions a PC member outside the subarea needs, written as setup for the problem, not a survey. Fold related work here only if the contrast with prior designs motivates the design (common in verification papers).
- **Motivation (the core):** one of — a controlled experiment, a production trace/measurement study, a labor/effort measurement, or a worked real example. State setup, number, and takeaway as a claim, e.g. "Figure 2 shows X: Y% of Z is spent on W because V."
- **Observations / challenges:** numbered, each mapped one-to-one to a design component in §4 ("Challenge 1 → §4.1"). Study-style papers present observations as findings with implications.
- End with a Summary/Implications paragraph that hands off to §3.

## 6. §3 Overview
- Architecture figure with numbered flow; walk one operation, request, update or proof end to end on the running example.
- State the **system model** (what runs where), **failure model** (crash, partition, Byzantine, none), **threat model/TCB** if relevant, and key assumptions, tersely and early (bold run-in paragraphs work).
- Design goals/principles if they help (DG1–DG3). Give explicit scope: what X deliberately does not do.
- Roadmap by challenge: "§4.1 addresses Challenge 1..."

## 7. §4 Design (one subsection per challenge)
Pattern per subsection: **Challenge** → **strawman and why it fails** → **mechanism** (with a figure or pseudocode when the algorithm is the contribution) → **corner cases, failure and recovery, fast/slow path**.
- Separate mechanism from policy, control plane from data plane, trusted from untrusted components, when applicable; say which side each decision lives on.
- Explain with the running example from §2/§3. Keep key definitions and top-level theorems in the body; push full proofs, protocol listings and long case analyses to an appendix/supplement.
- Fast path gating and fallback (budgets, thresholds, abort/retry semantics) are explicit.
- Operational papers: organize by bottleneck (workflow → analysis → optimization → mini-evaluation) and add "What If?" alternatives.

## 8. §5 Implementation
Short: base system and versions, lines of code (≈54% report it), notable engineering that readers would otherwise ask about, how much changes for an application (porting effort), open-source status. If the evaluation depends on emulation or special hardware, say so here and measure fidelity.

## 9. §6 Evaluation (≈25–30% of technical content)
1. **Opening paragraph:** numbered questions ("How does X compare with ... end to end?", "Which component contributes how much?", "How does X scale/fail?", "What does X cost?") or an up-front list of findings with numbers. Sections map to questions.
2. **Setup:** exact testbed (CPU/GPU model and count, memory, NIC/link, OS/kernel version, pinned cores, power management off), software versions, workloads and traces (published production parameters or real traces; dataset statistics table), metrics defined (p99, SLO attainment, goodput, MFU, GPU-hours...), baselines and why they are right (state of the art + state of practice + your own intermediate variant that removes the idea).
3. **End-to-end results:** headline versus strongest baseline across multiple workloads/models; report ranges; state each takeaway as a sentence.
4. **Ablation/breakdown:** one experiment per named insight; show what each contributes.
5. **Sensitivity, scale, failure:** scaling sweeps, skew/load/size, failure injection or recovery time, multi-tenant interference.
6. **Overheads and costs:** idle-case, CPU/memory/bandwidth, planning time, machines/dollars/carbon saved. Include effort numbers for formal work (proof/code ratio, verification time, TCB size) and bug tables for testing work (reported/confirmed/fixed, class, severity, same-budget baselines).
7. **Honest limits:** regimes where gain is small or negative; baselines that win somewhere; gap to ideal. Say "we do not have a good explanation" rather than inventing one.
For papers with no strong baseline (new problems), compare against ablated versions and idealized bounds and say why no baseline exists.

## 10. §7 Discussion, Limitations, Related Work; §8 Conclusion
- **Limitations:** specific and bounded, ideally quantitative ("no gain above 50% local memory", "does not support non-monotonic functions", "assumes mutually trusting tenants"). Separate false positives from limitations in testing papers. State the trusted base in verification papers.
- **Discussion:** generality (other hardware/apps), rejected alternatives, lessons from deployment (imperative sentences), what changed over time.
- **Related Work:** grouped by axis of difference; end each group with how X differs mechanistically. No laundry lists; no disparagement. Place it earlier (after §2) when the contrast motivates the design.
- **Conclusion:** 3–5 sentences: problem, insight, result, what it opens up. No new claims.

## 11. Figures and tables
- Figure 1: the architecture or the motivating measurement; readable in grayscale; self-contained caption stating what is plotted and the takeaway.
- Each figure appears in the text with a claim sentence naming the trend, the number and the reason.
- Tables: prior-work feature matrix (when more than 3 prior systems), dataset/workload statistics, testbed, LoC/proof effort, bug tables.
- Put legends inside figures; consistent colors for the same system across figures; log axes labeled.

## 12. Pre-submission audit
- First-sentence skim: reading only first sentences of paragraphs in §1–§2, can a stranger recover the tension, insight and result?
- Every number in the abstract/intro traced to a figure or table.
- Every contribution bullet has an experiment or argument.
- Each challenge in §2/§3 maps to a subsection in §4 and an experiment in §6.
- Assumptions, threat/failure model, limitations present and specific.
- Strongest baseline named; at least one regime where X loses is reported.
- No diary narration, no unquantified comparatives, no unexplained acronyms, consistent system name.
- Run `scripts/lint_osdi_draft.py` on the draft.
