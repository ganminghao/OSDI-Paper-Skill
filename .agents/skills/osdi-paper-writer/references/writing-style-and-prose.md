# Writing style and prose guide for OSDI papers

Table of contents
1. Measured norms
2. Claim-led paragraph geometry
3. Precision over hype
4. Numbers, ranges and honest regimes
5. Figures, tables and cross-references
6. Verbs, voice and sentence craft
7. Six before/after rewrites
8. PC red-team checklist (champion and detractor)

## 1. Measured norms (OSDI '22–'26)
| Feature | Measured | Use it as |
|---|---|---|
| Abstract length | median 188 words (IQR 158–216), ~8 sentences | target 160–220 |
| Abstract with a number | 80% (60% in last sentence) | always include headline numbers |
| Pivot word in abstract | 85% | name the problem with however/unfortunately/but |
| "we <verb>" | ~6 per 1,000 words (IQR 5–8) | name the actor; avoid hiding behind passives |
| Passive participle patterns | ~5.4 per 1,000 words | fine in moderation |
| Intensifiers in body | ~0.7 per 1,000 words (abstracts ~2.8) | essentially absent; replace with numbers |
| Section references | median ~22 per paper | tie claims to sections |
| Figure mentions | median ~39; tables ~8 | every claim has a pointer |
| Limitations language | in ~79% of papers | state limits yourself |
| LoC reported | ~54% | report implementation size |

## 2. Claim-led paragraph geometry
Every paragraph does one job. Structure: **claim → mechanism or evidence → implication or hand-off**.
- The **first sentence is a falsifiable claim or takeaway**, not a topic label: "Tail latency is dominated by head-of-line blocking in the softirq path" rather than "We now discuss tail latency".
- The middle supplies the mechanism or the number and where it comes from (Figure/§).
- The last sentence says what follows from it for the design or the next paragraph.
For how sentences inside the paragraph connect (Given → New relay, constant subject, colon/semicolon unpacking, which connector to use) and six sentence-by-sentence paragraph templates, read `paragraph-flow-and-cohesion.md`. In the corpus, `This/These/Such + noun` and `To + verb` openers carry most links; `Moreover/Furthermore/It is worth noting/First and foremost` are rare or absent.
**Skim test:** read only the first sentences of every paragraph in §1–§2. They should read as the argument of the paper. Reviewers do exactly this under load.
Length: aim for 100–180 words per paragraph; over ~220 words, split. A paragraph that makes two claims is two paragraphs.

## 3. Precision over hype
- Delete "very", "extremely", "highly", "clearly", "obviously", "dramatically", "revolutionary", "tremendous", and avoid "novel", "significantly" unless statistical. Replace with the quantity.
- "Scalable", "efficient", "lightweight", "practical", "low overhead" need numbers, thresholds or a pointer ("scales to 12,288 GPUs (§6.3)").
- Replace "state-of-the-art" with the system's name when you can.
- Claim only what the experiment shows: "on four workloads", "up to", "across 16 protocols". Use "first" only when you can defend it in one sentence with the criteria.
- State what you did not do: "MemLiner is designed to optimize throughput, not latency."
- Be fair to prior work: describe what it does well, then the mechanism by which it fails in this setting. No disparagement.
- Define terms once, use them consistently (TTFT, goodput, SLO attainment, TCB). Keep one name per concept.

## 4. Numbers, ranges and honest regimes
- Prefer ranges and conditions to one cherry-picked average: "1.5–6× throughput and up to 43% lower latency", "30.3–88.3% on the I/O microbenchmark", "3–19.8× lower p99".
- Always give the comparison basis: "2.1× higher goodput than vLLM at a 2 s TTFT SLO on trace T", not "2.1× faster".
- Give units and scale: GPU-hours, machines saved, dollars, carbon, MFU, proof-to-code ratio, verification minutes.
- Translate scary numbers into operator terms (e.g. a 21% false-positive rate as "about one false positive per developer per twenty years").
- Report the regime where the result is weak or negative and explain it, or say you have no explanation.
- Report variance (runs, std dev, interquartile mean) and testbed conditions (hyperthreading off, cores pinned).
- Never invent numbers. If an experiment is missing, write `[TODO-EXP: ...]` and state what outcome would support the claim.

## 5. Figures, tables and cross-references
- Caption = what is plotted + the takeaway ("Figure 3: P99 TTFT vs. request rate. Strata sustains 3.1× the rate of vLLM at the same SLO."). The figure should be understandable without reading the text.
- In text, narrate figures as: **pattern + number + mechanistic reason**. "Throughput saturates at 12 cores (Fig. 5) because every request takes the same lock."
- Use `§X.Y` pointers forward and backward ("as described in §3.2", "we evaluate this in §6.4"). Forward pointers in the intro let reviewers jump to evidence.
- Number problems/challenges/observations and reference them by number later.
- Avoid placing key claims only in figures; state them in text.
- Keep naming consistent across plots and text (same system and baseline names/colors).

## 6. Verbs, voice and sentence craft
- Name the actor and use precise transitive verbs: *decouples, bounds, amortizes, coalesces, pipelines, batches, elides, enforces, validates, reorders, migrates, speculates, confirms, rolls back*. Avoid "utilizes", "leverages" (unless nothing else fits), "performs", "does", "is able to".
- Prefer active voice with "we" for design decisions and "X" for system behavior ("The tracker decides which peer to fetch from").
- Put the new/important information at the end of the sentence; keep sentences under ~30 words in explanations of mechanisms.
- Avoid nominalizations ("the utilization of" → "using"), stacked acronyms, and hedges ("somewhat", "a bit").
- Use present tense for the system and the paper's content; past tense for what experiments did.
- Use parallel structure in lists (contributions, challenges, questions).
- Introduce the running example early and refer back to it by name.
- Use one-sentence transitions that state the logical link ("This mismatch causes three problems", "Although the insight is simple, implementing it is challenging").

## 7. Six before/after rewrites (illustrative; numbers and systems are placeholders)

**A. Abstract**
- Before: "Caching is very important in modern systems. We propose a novel cache called XCache that is highly efficient and significantly outperforms existing caches."
- After: "Flash caches for [workload] write [A] times more data than they admit, shortening device lifetime and raising carbon cost. The waste stems from [mechanism]: garbage collection rewrites objects that the cache could instead admit. XCache turns every flash write, including GC writes, into an admission opportunity [key insight]. XCache implements [mechanism in one sentence] on [base system, LoC]. On [traces], XCache reduces writes by [X]× and cost by [Y]% versus [strongest baseline] at equal hit ratio."

**B. Intro pivot (problem → strawman)**
- Before: "Prior systems are slow. We first tried batching and then compression, but they were not enough."
- After: "Batching amortizes the syscall but not the copy, so it saves at most [N]% in our trace (§2.2). Compression cuts bytes but moves the bottleneck to the CPU, whose utilization rises to [M]% (§2.3). Both leave the per-request fixed cost [C] µs untouched."

**C. Motivation takeaway**
- Before: "Figure 2 shows the latency of various configurations."
- After: "Figure 2 shows that p99 latency doubles once more than [K] threads share a core, because the polling loop of [legacy design] occupies the core even when idle."

**D. Design subsection opening**
- Before: "In this section we describe the scheduler."
- After: "Challenge 2: stale cache state breaks placement. A scheduler that ignores cache-load latency sends requests to nodes that look idle but are still loading (§2.3). The scheduler therefore models load time per tier and treats concurrent requests for the same context as one."

**E. Evaluation figure walkthrough**
- Before: "As shown in Figure 8, our system is much better than the baselines."
- After: "Figure 8 shows that [X] sustains [N]× the request rate of [baseline] at the same P99 TTFT SLO. The gap widens with context length (3.4× at 128K tokens vs. 1.6× at 8K) because longer contexts spend more time in cache loading, which [X] overlaps with prefill."

**F. Related work comparison**
- Before: "Many systems have studied caching [1–15]. Our work is different."
- After: "Hierarchical caches [1–4] place objects by recency but treat loading as free; [X] schedules around load latency. Delay-hit-aware caches [5–6] help single-tier caches; [X] extends the idea to multi-tier KV caches where a miss spans PCIe and SSD."

## 8. PC red-team checklist
Read the draft twice: once as the **champion** (what is the best reason to accept, and does the paper make it unmissable?) and once as the **detractor** (what kills it at the PC meeting?).

Champion questions
- Is there a one-sentence insight a PC member can repeat?
- Is the problem measured, not asserted?
- Do the results follow from the insight (ablation)?
- Is there a surprising or elegant element (a named abstraction, a simple observation, a bug found)?

Detractor questions
1. **Incremental?** Would a reviewer say "this is X plus a trick"? Where is the new idea?
2. **Strawman baselines?** Are the strongest published systems and a "minus the idea" variant included? Are baselines tuned fairly?
3. **Unfair or narrow evaluation?** One workload, tiny scale, unrealistic traces, no failures, no overhead?
4. **Over-claimed generality?** Claims beyond what was tested?
5. **Hidden assumptions?** Threat/failure model, trusted components, hardware requirements, compatibility?
6. **Missing comparison to concurrent/closest work?** Is related work mechanistic?
7. **Unexplained results?** Cases where X loses or has odd numbers with no explanation?
8. **Does the complexity pay for itself?** Is there a simpler design that gets most of the gain?
9. **Reproducibility?** Testbed, versions, workloads, artifact?
10. **Writing:** can a stranger recover the tension, insight and result from first sentences? Are numbers sourced?
For each detractor point, write the one-sentence rebuttal and the page it lives on; if there is no rebuttal, that is the next experiment or edit.
