# Track playbooks (how each OSDI subarea is written)

Table of contents
1. How to use this file
2. ML / LLM systems
3. OS, kernel, virtualization, hardware
4. Storage and databases
5. Distributed systems, cloud, networking, operational ("experience") papers
6. Verification, testing, security
7. Exemplar sentences (verbatim, <25 words, to calibrate voice — do not copy)

## 1. How to use this file
Classify the paper into one track (or two), read that section, then use its checklist as a reviewer-expectation audit. Findings come from qualitative reading of abstracts, intros, motivation, overview, evaluation openings (not proofs or design middles). To see more examples: `scripts/search_osdi_corpus.py --track <track> --show-abstract` and `--fetch-fulltext <id>`.

## 2. ML / LLM systems
Sample read: compilers (Roller, Cocktailer, PipeThreader), scheduling (PCS), training/debugging (TrainCheck, data pipelines, Tessera), recommenders (Ekko), ML APIs (ChameleonAPI), networking for ML (UCCL-Tran), deployment (Conveyor). No LLM-serving paper was read in depth; fetch some before asserting serving conventions.

**Framing.** "X assumes A, but ML workloads have property B": parallelism mismatch (control flow on CPU vs data flow on GPU), uniform-layer assumption vs heterogeneous MoE layers, hardware-frozen RDMA transport vs evolving collectives, unconstrained search space vs hardware alignment. The cost is stated in a resource unit: GPU-hours, MFU, tensor-core utilization, compile hours, days undetected. 2026 papers name each failure so it can be cited later ("three compounding failures"; trap/storm/wall). Production anecdotes prove the problem is real (a famous multi-day silent training bug; operators disabling congestion control).

**Motivation (§2).** One figure or table with a concrete number (per-unit GPU utilization, tile reads 5mnk → 0.5mnk, overlap gain 41.6% vs 14.0%). Empirical studies are contributions (77 apps; a 90-day, 30K-job trace) with numbered observations mapped one-to-one to design components. §2 ends with a Summary/Implications paragraph that hands off to §3. Background is brief and definitional.

**Insights and abstractions.** Each paper has one new nameable primitive (rTile, uTask, sTask-graph, training invariants, movable tasks, control coalescing). Insight shapes: constrain the space so it becomes constructible and predictable; exploit workload determinism or regularity; move a decision from hardware to software; observe at the right level. Intros end with "challenges → how we address each" and a contribution list.

**Design.** Overview figure → abstraction → algorithm/mechanism → implementation; section titles map to components; pseudocode for construction/scheduling. Operational-track papers are organized per bottleneck: workflow → analysis → optimization → mini-evaluation, then future directions and rejected alternatives.

**Evaluation.** Open with findings or questions with numbers. Baselines: strongest current system plus your own intermediate variants that isolate the idea (same kernels without the new passes). Real models (LLaMA/Qwen/DeepSeek-class by 2025–26), real traces, batch/sequence regimes covering claimed use; simulators validated against testbeds (within ~5%); scale evidence where the problem occurs (thousands of GPUs; multi-vendor hardware). Metrics: compile time, kernel speedup, MFU, throughput, GPU-hours wasted, JCT and fairness, update latency, incorrect decision rate, detection within N iterations, false positives, tail flow completion time, CPU cores consumed. Report regimes where gains are small and gap to ideal; check numerical equivalence.

**Reviewer checklist.** (1) Quantified bottleneck up front (utilization/MFU/GPU-hours/stalls), ideally production. (2) A named abstraction explaining why the old approach fails; each component maps to a §2 observation. (3) Strongest baselines and own intermediate variants. (4) Realistic models and workloads. (5) Scale evidence or validated simulation + overhead of planning. (6) Ablation, regimes of weak gain, gap to ideal. (7) Generality and correctness (other hardware/frameworks, no accuracy change, false positives, SLO/fairness side effects). (8) Deployment/artifact credibility (production duration/scale, open source, traces, rejected alternatives for operational papers).

**LLM-serving conventions (read in depth: Sarathi-Serve osdi24-agrawal, DistServe osdi24-zhong-yinmin, Llumnix osdi24-sun-biao, Strata osdi26-xie-zhiqiang).**
- *Framing:* a named tradeoff between two serving metrics, shown on a single figure in the intro (Sarathi-Serve: throughput vs. time-between-tokens (TBT) tail latency depending on whether prefills or decodes are prioritized; DistServe: prefill and decode colocation couples TTFT and TPOT; Llumnix: memory fragmentation, queuing/preemption and heterogeneous priorities in continuous batching; Strata: I/O-bound hierarchical KV-cache loading plus "delay hits" for concurrent requests on the same context).
- *Metrics vocabulary:* TTFT, TPOT/TBT, P90/P99, SLO attainment (the proportion of requests meeting the SLO), goodput (max rate meeting an SLO attainment target such as 90%), cost per query. Define each in §2 and use them consistently; show SLOs per model/application in a table (e.g. relaxed vs. strict P99 TBT).
- *Insight style:* phase- or resource-level asymmetry (prefill is compute-bound while decode is memory-bound; fragmented small transfers underutilize bandwidth), turned into one scheduling or placement principle (stall-free batching with chunked prefill; disaggregate prefill and decode and co-optimize placement per phase; migrate requests across instances; cache-aware scheduling).
- *Evaluation:* open with numbered questions (Sarathi-Serve) or numbered key findings with multipliers (Llumnix, DistServe); testbed given exactly (GPU model/count, interconnect, cross-node bandwidth); models spanning sizes (7B to 175B/180B) and datasets for distinct application types (chatbot, code completion, summarization, long-document QA; ShareGPT-style conversation data, long-context datasets with average input/output lengths in a dataset table); baselines are vLLM, Orca, INFaaS, SGLang-class engines and hierarchical-cache variants; headline in the abstract is "up to N× higher rate or M× tighter SLO while meeting latency for over 90% of requests" or "P99 first-token latency up to 15×". Always include overhead of the mechanism (chunked prefill overhead, migration downtime, placement algorithm run time), ablation per technique, and a breakdown showing communication cost is small.

## 3. OS, kernel, virtualization, hardware
Sample read: MemLiner, Scalene, Ensō, Omniglot, Upgradvisor, TCLocks, ACCL+, a quantum-OS paper (QOS), PeeR (eBPF preemption), SynCord, Userspace Bypass, NOMAD (tiered memory), rxBisect, Arca, MPK-style persistent GPU mega-kernel.

**Pattern.** Name the legacy interface and the assumption it encodes, say why the assumption is stale (hardware trend: link speeds, µs NVMe, CXL, KPTI), then show a measurement on page 1–2 (a table or figure with real numbers). Then a named "Problem 1/2" or "Challenge 1–3" list. Introductions start from a hardware/kernel trend more than from a user-facing problem.

**Compatibility is a design goal, often stated as one** (minimize developer effort; minimize architecture change; unchanged lock APIs; non-intrusive for legacy apps). Papers openly compare against faster but less compatible baselines (io_uring, DPDK, SPDK) and claim "no code change" as their advantage. Performance claims are scoped by isolation context (with/without KPTI, VM vs bare metal; overhead versus isolation alone and versus unchecked FFI). Safety-driven designs reuse existing guard rails (verifier invariants, PMP/MPK, SFI, validation types) rather than inventing new ones.

**Interface style.** Either a new abstraction (streaming ring, split Rx rings, effects/continuations, SM-granularity task graph) or a transparent drop-in below an unchanged interface (locks, syscalls, GC). Show how the new interface covers several uses.

**Fast/slow path and failure.** Fast path gated explicitly (budget then spill to workers; only "hot" syscalls translated; combining disabled below ~4 waiters; synchronous fallback for multi-mapped pages). Abort semantics designed in (transactional page migration aborts if dirtied; ephemeral stacks; verified policy before live patch). Crash-consistency protocols were not seen in this sample.

**Assumptions.** Terse threat/trust/hardware assumptions early (bold run-in paragraph). Honest about emulation (e.g. measure emulation fidelity and argue conservative), engineering-sample hardware, ISA focus (x86_64), mutually trusting tenants.

**Evaluation.** Questions or microbenchmarks → real apps (Redis, Memcached, Nginx, TPC-C, Spark, Cassandra, LLM serving). Dense exact testbed: CPU model/cores, NIC/switch/link, kernel version, hyperthreading and frequency scaling off, cores pinned. Both state-of-the-art and state-of-practice baselines. Overhead as its own item (preempt-resume cycle in ns; tracer overhead %). LoC/porting effort. Honest negative results (ranges with negative minima, "we do not have a good explanation").

**Style.** Dense kernel/hardware vocabulary with inline version names; bounded claims (ranges rather than averages: 30.3–88.3%); "we"; DG1–DG3 labels; Key Takeaway; roadmap paragraph at end of intro; open source stated.

**Reviewer checklist.** (1) Named legacy interface + baked-in assumption + measured failure on page 1–2. (2) One-sentence insight, usually an observation about an existing invariant. (3) Compatibility story and porting LoC. (4) Threat/trust/hardware assumptions incl. isolation primitive. (5) Fast vs slow path and fallback on abort/failure/exhaustion. (6) Safety argued not just claimed; say what the mechanism cannot catch. (7) Microbenchmarks isolating each decision + real apps on a precisely described testbed, with SOTA and state-of-practice baselines. (8) Overhead/idle-case numbers and a limitations section including conditions where gains vanish.

## 4. Storage and databases
Sample read: XRP, ListDB, eZNS, FairyWREN, WOLVES, Ote, Owl, NCC, BurstCBS, Tigon, Arctic.

**Framing.** Name the tradeoff and what existing designs give up ("bypass costs isolation and wastes CPU on polling"; "strict serializability costs rounds, locks, aborts"; "elasticity causes high delivery latency"). Consistency strength is bought with a stated condition (naturally consistent workloads with fallback; snapshots may need retry; non-linearizable scans in exchange for lock-freedom, with costs listed). Cost expressed in carbon, dollars, machines, cores. Tail latency (p99, P95 SLOs) is a first-class metric.

**Hardware-boundary papers (CXL, ZNS, PM, DPU)** open with measured device limits (latency, bandwidth, tiny coherent region) and turn them into a design principle ("separate data by synchronization requirements").

**Insights** are workload observations backed by a trace or measurement: on-disk structures rarely change; cross-host active tuples are a small set; every flash write is an admission opportunity; write metadata once as a checksummed package with a single ordering point.

**Correctness and recovery.** Formal model + crash testing (reorder between sfences, replay at 1000 random crash points, compare against per-op checkpoints); proof sketches of correctness and lock-freedom; named pitfalls shown to break prior systems; micro-logs of compaction state; epoch-based group commit. Honest limits (SQL subset, emulated CXL pod, single-file restriction).

**Evaluation.** Numbered questions; YCSB, TPC-C, FIO, TPC-H, real apps (RocksDB, WiredTiger); workload mixes copied from published production parameters; real traces. Named SOTA baselines, often tuned or fixed by authors (say so). Ablation by removing mechanisms. Repetition and variance (≥5 runs, std dev). Cost accounting (carbon, dollars, cores).

**Reviewer checklist.** (1) Concrete tension with numbers. (2) One falsifiable insight validated by measurement. (3) Explicit scope and assumptions. (4) Separation of concerns tied to scalability. (5) Correctness argument and failure/recovery story. (6) Strong fair evaluation (standard benchmarks or real traces, tuned baselines, ablation, scalability, tail, variance). (7) Cost/efficiency accounting and mechanism overhead. (8) For operational work, production evidence.

## 5. Distributed systems, cloud, networking, operational papers
Sample read: ServiceLab, Orion, Defcon, Chop Chop, Belfast, FlowANN, Trinity, ServiceRouter, Beaver, AFaaS, Quark, Owl, BurstCBS.

**Control plane vs data plane / mechanism vs policy** is the signature move: peers are simple state machines while trackers decide (policy interface, 55 policies across 106 use cases); controllers generate metadata while routers are self-configuring; untrusted brokers vs servers; developers define knobs, operators choose levels. When there is a split, the abstract says it in one sentence. Defend "centralization is not a scalability barrier" by sharding state and exchanging coarse views.

**Industry/operational papers write differently.** Motivation is the production system's scale and history, not a literature gap (lists prior internal systems and why each failed). Abstract leads with scale (millions of machines, petabytes per day). Evaluation is production data and case studies (typical-day plot, incident timeline, live-fleet scalability) rather than head-to-head baselines; the system's own predecessors are baselines. They say what cannot be shared. Contributions phrased as experience. A separate lessons section is common (imperative one-sentence lessons; reversals of earlier decisions reported). Machines saved, dollars, carbon, cores are the headline.

**Academic papers use measurement as the hook** (production traces, device characterization, numbered "gaps" or "idles" from production). A common pattern: "despite adopting prior techniques, latency remains hundreds of ms to seconds in production."

**Correctness/failure.** Fail-safe by invalidating (snapshot invalidated on failure), safety regardless of untrusted components, subtree repair "after the last byte", misspeculation first-class with rollback, drills and quarterly knob tests.

**Evaluation.** Numbered questions (sections map to them); failure injection (kill a replica then a shard; client failures); scalability sweeps; ablation ladders (Base, +A, +B); cost accounting; reproducibility details (pinned cores, hyperthreading off); large-scale emulation methods explained.

**Reviewer checklist.** Same eight as storage (§4), plus: say clearly which plane/layer each decision lives on; give scale and duration for production claims; include a lessons section and what could not be shared.

## 6. Verification, testing, security
Sample read: VeriSMo, Anvil, Basilisk, ValScope, EET, semisolates, DaisyNFS, Nimble, PoWER/Capybara, Oathkeeper, K9db, Compass.

**Framing.** Expressiveness vs automation (Basilisk, Anvil, PoWER); soundness vs coverage (testing: EET, ValScope, both use "hidden coupling in prior oracle", shown by a real bug prior tools miss, followed by a feature-support table); security vs overhead/trust (state what you refuse to assume: leaky search, enclaves, large TCB). The decomposition is the contribution: layers (VeriSMo), transaction boundary (DaisyNFS), two lemmas (Anvil), TCB handles safety only (Nimble).

**Intro skeleton.** Problem; why testing is insufficient ("cannot guarantee absence of bugs"); 2–3 numbered challenges, one per technique; contributions with headline number.

**Running example.** A real bug or attack reused from motivation through design to evaluation (ZooKeeper controller crash/liveness; a 20-year-old PostgreSQL bug; a MySQL SUM(DISTINCT) bug; Two-Phase Commit threaded through §3; a rollback attack on PIN guessing; shell commands). Evaluation re-uses the example as evidence.

**Formal content.** Body keeps the key definition or spec with each operator explained in plain English plus a trace figure, a proof sketch lemma, code listings for top-level theorems; appendix/supplement/TR holds full proofs and protocol listings; artifact appendix last. Standard tables: LoC split into executable/spec/proof/axiom/trusted.

**Guarantees and TCB.** Dedicated "Threat Model" subsection (trusted, in scope, out of scope: DoS, physical, timing); enumerate assumptions (TLA embedding, environment model, unverified API specs, verifier/compiler/OS) and test them (a bug found in the trusted spec is reported); TCB size as design goal with a disclaimer that SLoC is qualitative; scope guarantees ("for well-intentioned developers", protocol-level only, safety not liveness, crash faults only, not complete).

**Evaluation.** Numbered questions, or effort/correctness/performance triplet. Testing: bug tables (reported/confirmed/fixed, class, severity, latency; targets "extensively tested"; test duration and versions), same-budget comparisons. Verification: proof effort (proof/code 2–7x; 20x for the hardest layer; verification time 1–12 min; person-months), incremental change cost, an end-to-end check (client mounts it), one deep bug story, performance versus unverified baseline with places where it loses. False-positive and miss discussion.

**Style.** Scoped claims ("first verified...", paired with what the guarantee requires); words like trusted, assume, sound, by construction; related work sometimes early because the contrast with prior proof methods motivates the design; limitations as explicit paragraph or section; study-then-tool structure for empirical-rule papers.

**Reviewer checklist.** (1) Crisp falsifiable guarantee or oracle, what it excludes. (2) Threat model/assumption list, trust boundary. (3) Running example, ideally a real bug/attack. (4) Why prior tools/proofs fail, with table or concrete miss. (5) Decomposition that makes the hard part tractable, interface stated. (6) A real artifact with end-to-end evidence. (7) Effort and cost numbers incl. where you lose. (8) For testing: new/confirmed/fixed bugs on mature targets, classification, same-budget comparison, false positives, what it inherently misses.

## 7. Exemplar sentences (verbatim; calibrate voice, never copy)
Tension / mismatch
- "This incongruence between interface and data adds software complexity and I/O overheads, which in turn limits communication performance." (Ensō, osdi23-sadok)
- "While eBPF programs have grown dramatically in complexity, their execution model, which was originally designed for tiny packet filters, has remained largely unchanged." (PeeR, osdi26-carin)
- "However, the data pipelines responsible for loading, transforming, and delivering exabytes of training data have received significantly less scrutiny." (osdi26-chen-luofan)
- "In summary, decentralized systems were inefficient and difficult to operate, while centralized systems scaled poorly." (Owl, osdi22-flinn)
- "Unfortunately, memory isolation alone is insufficient to maintain safety." (Omniglot, osdi25-schuermann)
Pivot
- "However, using Rust for implementation does not guarantee correctness, and the use of unsafe Rust compromises the memory safety guarantee." (VeriSMo, osdi24-zhou)
- "However, set-semantic approximation reasons about inclusion or containment relations among result tuples, rather than how tuple values are computed." (ValScope, osdi26-lin-li)
Insight
- "Our key insight is that eBPF’s design inherently provides natural preemption points." (osdi26-carin)
- "Second, although changing object-access order in application threads would break the application semantics, changing that order in GC would not." (MemLiner, osdi22-wang)
- "We argue that these bottlenecks persist because storage systems operate reactively while training workloads are inherently deterministic." (osdi26-chen-luofan)
- "Non-determinism is an artifact of checking at too high of a level." (TrainCheck, osdi25-jiang)
- "every flash write, whether from the application or from garbage collection, is an opportunity to admit objects to the cache." (FairyWREN, osdi24-mcallister)
- "The key insight of Defcon is that not all product features provide equal value" (osdi23-meza)
- "we can separate these two concerns and focus the efforts of the TCB on guaranteeing safety." (Nimble, osdi23-angel)
Design principle / policy-mechanism
- "The design realizes a mechanism-policy split. Peers are simple and provide the mechanism for caching and transferring data chunks." (Owl, osdi22-flinn)
- "We advocate for keeping the former in the central control plane, but decentralizing the latter by transferring its function to L7 routers." (ServiceRouter, osdi23-saokar)
Guarantee / assumption
- "whenever Nimble produces a valid receipt for a request, Nimble respects linearizability." (osdi23-angel)
- "Anvil relies on trusted components, including the model of the environment, the shim layer, trusted external APIs, and the verifier, compiler, and OS." (osdi24-sun-xudong)
- "We assume the userspace code is untrusted, which could contain arbitrary code and data" (Userspace Bypass, osdi23-zhou-zhe)
Headline
- "PeeR reduces p99 latency for latency-sensitive requests by 3× to 19.8× over the current eBPF runtime" (osdi26-carin)
- "Tessera improves throughput by 20%–33% over our production baseline across five workloads at scales from 4,096 to 12,288 GPUs" (osdi26-hu-weifang)
- "In a geo-distributed deployment of 64 medium-sized servers, Chop Chop processes 43,600,000 messages per second with an average latency of 3.6 seconds." (osdi24-camaioni)
Limitation
- "MemLiner is designed to optimize throughput (by reducing interference and improving prefetching), not latency." (osdi22-wang)
- "The correctness of controllers verified by Anvil is not absolute." (osdi24-sun-xudong)
- "Basilisk is not guaranteed to be complete." (osdi25-zhang-tony)
- "Arca probably isn’t very beneficial for long-lived programs with consistent resource demands." (osdi26-srivatsan)
- "Compass does not protect against DoS attacks from the server." (osdi25-zhu-jinhao)
Evaluation question / transition
- "Can VAL S COPE find logical bugs that are missed by existing approaches?" (osdi26-lin-li)
- "How burdensome is expressing and proving protocols using Basilisk?" (osdi25-zhang-tony)
- "Although the insight behind this design is simple, it is challenging to implement in practice." (Ensō, osdi23-sadok)
- "We structure this discussion as a series of “What If” questions." (osdi26-chen-luofan)
Deployment
- "Degradation systems require high and regular commitment from product teams." (osdi23-meza)
- "Assuming a developer writes one diff per day, they will experience a false positive about once every 20 years!" (ServiceLab, osdi24-chow)
