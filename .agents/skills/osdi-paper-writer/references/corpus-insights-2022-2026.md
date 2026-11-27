# Corpus insights: OSDI 2022–2026

Table of contents
1. What was studied and how much to trust it
2. Shape of the conference (counts, topics, 2026 changes)
3. Titles and system names
4. Abstracts
5. Full-paper structure and style statistics
6. The twelve Jay Lepreau Best Paper winners
7. What separates the Best Papers (cross-cutting patterns)

## 1. What was studied and how much to trust it

- **Catalog:** all 346 technical-session papers from OSDI '22 (49), '23 (55), '24 (53), '25 (53), '26 (136), scraped from usenix.org with title, session, abstract, Best Paper flag. Keynotes excluded. Full list: `osdi_2022_2026_catalog_compact.jsonl` (search it with `scripts/search_osdi_corpus.py`).
- **Full texts:** 60 papers (all 12 Best Papers + 48 stratified by year and track), extracted with pdftotext. 56 parsed into sections by a heuristic parser; section-share numbers below are rough (two-column extraction, non-standard headings). Treat them as "order of magnitude" norms, not rules.
- **Qualitative reads:** five parallel readers covered Best Papers (12), ML/LLM (11), OS/kernel/virt/HW (15), storage+DB+distributed+cloud (22), verification/testing/security (12). They read abstracts, introductions, motivation, overview, evaluation openings and limitations; they only skimmed design middles and proofs. Claims about those parts are not made here.
- **Track labels** (`ml_llm_systems`, `os_kernel_virt_hw`, `storage_db`, `distributed_net_cloud`, `verification_testing_security`) are keyword heuristics over session + title + abstract. Good for browsing, not for statistics.
- **Caveat on the ML sample:** the five-reader ML sample contained no LLM-serving paper. Four flagship serving papers were added afterwards and skimmed (abstract, intro, evaluation opening): Sarathi-Serve, DistServe, Llumnix (OSDI '24) and Strata (OSDI '26); their conventions are in `track-playbooks.md` §2. Those four are not part of the section-statistics (64 full texts exist on disk in the build workspace; the statistics above use the original 56 parsed of 60). For other serving papers, search the catalog and fetch full texts before asserting conventions.

## 2. Shape of the conference

| Year | Papers | Notes |
|---|---|---|
| 2022 | 49 | OS/kernel, verification and ML each ~20%; far memory, persistent memory, formal verification sessions |
| 2023 | 55 | session names were playful ("Train/Store/Verify Your Bits") |
| 2024 | 53 | ML systems share jumps to ~34%; dedicated LLM-serving session |
| 2025 | 53 | "AI + Systems" I–III; verification share falls to ~13% |
| 2026 | 136 | 2.5x larger; ~33% ML/LLM, ~29% OS/kernel/virt/HW; "Operational Systems" papers appear (about 17 titles carry that label); sessions on KV cache, MoE, RL training, CXL tiering, agentic AI |

Evolution of motivation in ML systems: 2022–23 compiler/abstraction mismatches on small models; 2024 scheduling and application-level ML; 2025 LLM-era hardware (Hopper/MI300X, FlashAttention, Mamba2); 2026 production pre-training at 10K+ GPUs, MFU, GPU-hours wasted, serving at scale. The common move shifted from "make operators faster" to "keep thousands of accelerators from idling".

## 3. Titles and system names

- 76.6% of titles are `Name: subtitle` (2022 73%, 2023 76%, 2024 68%, 2025 70%, 2026 84%). Mean 9.25 words (IQR 7–11).
- 80% of named titles use a one-word name before the colon.
- Subtitle shapes: ~53% noun phrase ("A Streaming Interface for NIC-Application Communication"), ~25% gerund ("Preventing Tiny Performance Regressions at Hyperscale..."), ~20% article + noun phrase. Rare: question or "Towards" (≈1% each).
- Commonly used subtitle words: *for*, *with*, *via*, *efficient*, *scalable*, *memory*, *distributed*, *training*, *serving*. The subtitle names what the system does or enables, often with the scale or setting ("at Hyperscale", "for Large Language Model Serving").
- A few Best Papers have no colon (e.g. "Triangulating Python Performance Issues with SCALENE", "Controlling Opaque-Component Effects with Semisolates and Try", "Building Bridges: ..." does). A name is not mandatory; a clear verb phrase is.

## 4. Abstracts

- Length: mean 186 words, median 188, IQR 158–216 (2025 median 175, 2024 204). Best Papers median 180. Median 8 sentences (IQR 7–9).
- 80% contain at least one number; 60% have a number in the final sentence; 47% contain an explicit speedup/percentage form; ~37% mention production, deployment or open source.
- Pivot/problem language ("however", "unfortunately", "challenge", "bottleneck", "overhead", "limit"): 85%. Mentions of prior or existing work: ~70%. Insight language ("observe", "insight", "we find", "we argue"): ~40% (up to ~48% in 2026). "We present/propose/design/introduce/build": ~73%. Mentions implement/evaluate/deploy: 82%.
- Openers: "This paper..." and "We present..." are the most frequent first words but together under 10%; most abstracts open with a trend or workload ("Serverless computing...", "Large language models...", "Distributed protocols are..."). Abstracts that open with a specific measurable pain read faster than "X is important".
- Intensifier use is not zero (novel appears ~94 times across 346 abstracts, "significantly" 41, "highly" 31), but these are mostly filler; the strongest abstracts replace them with numbers.
- Typical five moves: (1) context/stakes; (2) why current systems fall short, with a specific mechanism; (3) the key insight; (4) what the system is/does; (5) implementation and quantified results versus strongest baselines, sometimes deployment.

## 5. Full-paper structure and style statistics (56 parsed full texts)

- Length: median ~14.1K words in extracted text including references (OSDI technical content limit is 12 pages plus references).
- Top-level sections: median 7. Almost all have Introduction (100%), most have Evaluation (~63% by title match), Conclusion (~63%), Related Work (~61%); Implementation as its own section ~25%; Background/Motivation ~30% by title (many fold motivation into §2 with a different name).
- Introduction ≈ 11% of body words (median ~1,200 words, IQR ~1,050–1,470), typically 4–6 dense paragraphs in extraction. Explicit contributions list or "in summary" paragraph: ~45% by phrase match (undercounted: many use bullets). Figure 1 referenced in the intro: ~54%.
- The system name usually first appears around the middle of the intro (median position 0.45) when it is not already in the opening paragraph; many Best Papers name the abstraction before the system.
- Cross-references: median ~22 section references (§x or "Section x") and ~39 figure mentions and ~8 table mentions per paper. Papers are heavily self-indexed.
- Voice: "we <verb>" ≈ 6 per 1,000 words (IQR ~5–8); passive past-participle patterns ≈ 5.4 per 1,000 words; vague intensifiers (very, extremely, highly, significantly, dramatically, novel, clearly, obviously...) ≈ 0.7 per 1,000 words in the body (much lower than in abstracts).
- Limitations: the word "limitation" appears in ~79% of papers; a named Limitations/Discussion section is common (~12% by title in the parsed set, more as paragraphs).
- Implementation size (LoC) is reported in ~54% of the sampled papers.
- Explicit evaluation questions (RQ/"we answer the following questions"): ~29% by regex, but qualitative readers found numbered questions or an up-front findings list in the majority of papers they read (XRP, NCC, Tigon, Belfast, Arctic, AFaaS, SR, Chop Chop, Owl, Ekko, UCCL, TrainCheck, PCS, Conveyor...). Use them: they are cheap and reviewers like them.
- Best Papers vs. rest (n=12 vs 44; too small for significance): near-identical word counts and sections; Best Papers mention figures less (≈25 vs ≈40) and run slightly fewer intro paragraphs. Do not read this as "fewer figures win"; read it as "polish and idea clarity, not volume, distinguish them".

## 6. The twelve Jay Lepreau Best Paper winners

For each: tension → insight → architecture → evidence → writing lesson. (From reading abstracts, intros, motivation, overview, evaluation openings, limitations.)

**2022**
- **MemLiner** (far-memory runtime). Tension: far-memory swapping relies on locality but GC tracing and the app touch the heap in uncoordinated order, giving two disjoint working sets. Insight ("working set alignment"): GC may reorder tracing freely, the application may not, so align GC tracing to the application's access path. Architecture: per-thread priority queues fed by read/write barriers. Evidence: up to 2.5x across 5 cloud apps under G1/Shenandoah; prefetch coverage/accuracy. Lesson: motivation is a controlled experiment that makes the problem visible before the idea; intro splits the problem into named Problem 1 / Problem 2.
- **XRP** (in-kernel storage functions with eBPF). Tension: microsecond NVMe exposes the kernel stack (~half of latency); bypass gives up isolation and sharing. Insight: storage engines keep indexes in a few large, stable files, so only a small "metadata digest" must be passed to an NVMe-driver hook; backed by a 24-hour extent-stability measurement. Evidence: four numbered questions; baselines read(), io_uring, SPDK; gains up to 2.5x on a B-tree store and up to 24% on WiredTiger. Lesson: scope limits (one file at a time, stable structures, slow-path fallback) are written as design principles, not confessions.

**2023**
- **Scalene** (Python profiler). Tension: speeding up Python means pushing work into native libraries, but profilers can't separate Python from native time. Insight: exploit Python's signal-deferral behavior to attribute time; add threshold-based memory sampling and a new "copy volume" metric. Evidence: accuracy microbenchmarks, overhead, user case studies, adoption numbers. Lesson: a tool paper wins with a new measurable quantity plus proof of use; no limitations section is a weakness.
- **Ensō** (NIC-application streaming interface). Tension: NIC and software evolved but the packetized descriptor-ring interface did not ("impedance mismatch"). Insight: stream data through a ring buffer of bytes with reactive notifications. Architecture: FPGA SmartNIC + library; one abstraction carries raw packets, messages, bytestreams. Evidence: microbenchmarks that isolate each problem, then 4 apps; single core at 100 Gbps line rate (148.8 Mpps). Lesson: the intro names three problems and each maps one-to-one to a benefit; admits "the insight is simple" but hard to implement.

**2024**
- **ServiceLab** (Meta pre-production performance testing). Tension: 0.01% regressions matter at fleet scale but test machines are noisy. Insight: choose "nearly identical" cloud machines using large variance studies; choose an ensemble of statistical models per service. Evidence: production data (5,560 flagged changes, 57% true positives, 21% false positives, seven years). Lesson: translates a scary false-positive rate into developer terms (about one per twenty years); no conventional Evaluation section, uses "Production Experience".
- **VeriSMo** (verified security module for confidential VMs). Tension: Rust's memory safety does not give correctness; unsafe Rust breaks it; an untrusted hypervisor can interrupt anytime. Insight: two-layer verification (machine-model layer for hypervisor interference, implementation layer with permission-based reasoning). Evidence: ~6 min to verify, near-zero overhead, 32 unsafe blocks versus 150/235 in unverified alternatives, plus a real attack found in AMD's SVSM. Lesson: close with a concrete found bug explained step by step.
- **Anvil** (verified Kubernetes controllers). Tension: reconciliation is liveness; verified-systems work targets safety. Insight: "Eventually Stable Reconciliation" as one concise TLA formula plus a fault model "faults can happen arbitrarily often but eventually stop". Evidence: three controllers, proof-to-code ratio 4.5–7.4, <3 min each, performance parity; bugs found in unverified reference controllers and in the authors' own trusted spec. Lesson: states the two challenges (general-but-concise spec; proof that code implements it) then answers each; Discussion opens by saying the guarantee is not absolute and lists trusted components.

**2025**
- **Basilisk** (provenance invariants). Tension: decidable logics restrict protocols; undecidable ones push invariant search onto the developer (months for Multi-Paxos). Insight: Provenance Invariants (relate a local variable to the step that produced it) and atomic sharding to derive them automatically. Evidence: 16 protocols outside EPR including Multi-Paxos, compared against Kondo; first six protocols used to develop the ideas, the rest to test them. Lesson: one running example (Two-Phase Commit) throughout; admits the impossibility result then claims a practical win; honest dev/test split.
- **Omniglot** (safe interactions with foreign languages). Tension: safe languages calling foreign libraries re-expose the vulnerabilities safe languages remove; isolation alone doesn't preserve type/aliasing invariants. Insight: sandbox foreign code and wrap results in validate-before-use types without copying. Evidence: ~0.5% overhead versus isolation alone; runtimes on RISC-V PMP and x86 MPK. Lesson: running example `aes_encrypt` introduced with "can you spot the safety violations?"; explicit threat model and strong/weak runtime classification.

**2026**
- **Data pipelines for LLM pre-training** (Operational Systems). Tension: compute and collectives get attention, data pipelines "significantly less scrutiny". Insight: storage is reactive while training is deterministic, so make storage proactive. Names three bottlenecks (Cross-DC Latency Trap, Initialization I/O Storm, Transformation Wall). Evidence: 30K jobs over 90 days, 5 representative traces; 16,800 → 4,000 wasted GPU-hours, −40.8% load time, −63.2% stalls. Lesson: a "What If?" section argues against alternatives the authors rejected.
- **ValScope** (logical-bug detection in DBMSs). Tension: equivalence-based metamorphic testing shares buggy operators and set-semantic approximation misses value corruption. Insight: value-semantic approximation unified with set-semantic reasoning via approximation propagation over the AST. Evidence: 67 bugs in 6 DBMSs (57 confirmed), more than 6 baselines in a 24-hour comparison. Lesson: Figure 1 in the intro is a real MySQL bug, then explains exactly why each prior approach misses it; Discussion separates false positives from limitations.
- **Semisolates and try** (controlling effects of opaque components). Tension: containers isolate fully but users want partial isolation in their current environment. Abstraction named "semisolate" with four desiderata (introspect, apply, stack, manipulate). Evidence: behavior equivalence by filesystem checksum, 1.0–8.3x overhead vs vanilla, much faster than Docker, deployment anecdotes. Lesson: opens with shell snippets before any abstraction; separates core requirements from nice-to-haves; adversarial behavior explicitly out of scope.

## 7. What separates the Best Papers (cross-cutting patterns)

1. **Mismatch framing.** Every intro frames "designed for X, world is now Y" instead of "X is important": interface vs. modern NICs; safety vs. liveness; reactive vs. deterministic; set vs. value semantics; decidable vs. undecidable logic. A pivot word ("However", "Unfortunately") appears in about ten of twelve intros.
2. **Mechanistic failure of prior work.** They can point to the reason: needs a remote JVM; query pairs share the same buggy operators; SPDK loses ~3x when threads outnumber cores; isolation without validation.
3. **Insight as a short observation**, often an asymmetry or restriction that makes the problem tractable (GC reordering is semantically free; files are stable; weaker return type; workload determinism), usually confirmed by a quick measurement or argument before the design.
4. **A named abstraction reused everywhere** (10 of 12): working-set alignment, metadata digest, copy volume, Ensō Pipe, ESR, Provenance Invariant, OGVal, semisolate, approximation model, trap/storm/wall.
5. **Concrete artifact before abstraction**: running example, real bug, shell snippet, or measurement figure on page 1–2, reused in design and evaluation.
6. **Contributions are 3–4 testable bullets** mixing concept, artifact and evidence; headline numbers appear in abstract and intro.
7. **Background does work**: it is a measurement or a worked example, or quantifies labor ("months", "two person-weeks"), never a textbook summary.
8. **Limitations are specific and bounded**, often quantitative: no gain above 50% local memory; one file only; enumerated trusted base; non-monotonic functions unsupported; out-of-scope timing side channels.
9. **Evaluation honesty**: contextualize scary numbers; separate dev and test sets; report bugs found in your own system/spec; strong baselines; modest gains stated as modest.
10. **Evaluation form follows claim type**: performance systems ask 2–4 numbered questions; verification reports effort (LoC ratio, verification time) and coverage; testing counts bugs; experience papers use production aggregates.
11. **Rejected alternatives** are discussed explicitly ("What If?", placement/runtime choices justified by measurement).
12. **Scope is a feature**: say what the system is deliberately not, and what the user must still do.
