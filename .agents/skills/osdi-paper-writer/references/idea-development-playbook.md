# Idea-development playbook: from observation to an OSDI paper

Table of contents
1. The engine in one page
2. Step-by-step moves (with corpus examples)
3. Turning engineering into an insight
4. Paper archetypes and what each must prove
5. Diagnostic questions and upgrade moves
6. Anti-patterns

## 1. The engine in one page

Accepted OSDI papers (and especially the twelve Best Papers of 2022–2026) follow one arc, whatever the subarea:

1. **Mismatch** — an interface, assumption or design that was right for an older world is now wrong ("designed for X, the world is now Y").
2. **Tension** — because of a hidden coupling, today you get A or B, not both.
3. **Hook** — something concrete and measured, shown early: a controlled experiment, a production number, a real bug, a command line.
4. **Failure of prior work and strawmen** — the exact mechanism by which existing systems and the obvious fixes fall short.
5. **Insight** — a short observation (often an asymmetry, an invariant, or a restriction) that makes the problem tractable; named.
6. **Mechanism** — challenges the insight creates, each answered by one mechanism, with fast/slow paths, failure handling and stated scope.
7. **Proof** — evaluation questions that test exactly the claims made, against strong baselines, with honest regimes where the gain shrinks.

Why reviewers reward this arc: they read many papers under time pressure and decide on whether (a) the problem is real, (b) the idea is simple enough to remember and non-obvious, (c) the results follow from the idea, not from engineering effort. The arc makes each of those checkable in the first two pages.

## 2. Step-by-step moves (with corpus examples)

### 2.1 Mismatch ("designed for X, world is now Y")
Name the legacy artifact and the assumption baked in, then the change that broke it.
- Ensō: the packet-buffer NIC interface "unchanged for decades" vs. offloads and batching.
- Anvil: verification effort aimed at safety, but controllers need liveness (reconciliation).
- LLM data pipelines: storage systems are reactive while pre-training is deterministic.
- NOMAD: page management assumed 2–3 orders of magnitude between memory tiers; CXL/Optane are within 2–3×.
- Basilisk: decidable logics restrict protocols; undecidable logics push invariant search to the developer.
Test: can you complete "X assumes ___, but now ___"? If not, the paper is probably an optimization, not yet a design.

### 2.2 Tension with two axes
"Today you can have ___ or ___, but not both, because ___." The "because" is the hidden coupling the paper will break. Examples: isolation vs. compatibility and speed (kernel bypass gives up the file system and sharing); expressiveness vs. automation (invariants); small regression detection vs. noisy machines; fidelity vs. utilization (quantum OS); throughput vs. tail TBT (LLM serving).

### 2.3 Hook before abstraction
Put a concrete artifact on page 1–2 and reuse it in design and evaluation.
- Measurement: tile reads 5mnk → 0.5mnk; GPU idle share; 39% of PCIe spent on metadata; 90% CPU on a 50% share.
- Controlled experiment: MemLiner turns GC on/off and traces page faults before introducing alignment.
- Real bug: a MySQL logical bug in the intro of ValScope, a ZooKeeper controller crash in Anvil, a 20-year-old PostgreSQL bug.
- Labor cost for formal papers: "months" to derive an invariant for Multi-Paxos.
- Command lines: `try` shows shell snippets before defining semisolates.
If you have no hook, the first experiment to run is the one that would reveal the wall: a profile, a trace analysis, a microbenchmark of the legacy interface.

### 2.4 Mechanistic failure of prior work and strawmen
Do not write "prior work does not handle X". Write why: Semeru needs a remote JVM; paired queries "share the same buggy operators"; SPDK loses throughput when threads outnumber cores; isolation without validation leaves type invariants broken; per-lock delegation needs rewriting 180k call sites.
- List 2–3 strawmen (the cheapest fixes a reviewer will suggest first) and kill each by measurement or argument. Present them as analysis ("this fails because..."), never as a diary ("we first tried...").
- When a reviewer could ask "why not just ___?", the answer belongs in the paper. Some Best Papers add a "What If?" section on rejected designs (P2P loading, dedicated transformation cluster, AI-native storage).

### 2.5 The insight
Write it as one sentence a reader could repeat. The corpus shows recurring shapes:
- **Free vs. constrained reordering:** GC order is free, application order is not → align GC to the application.
- **Stability:** files holding indexes rarely change → pass a small metadata digest to the NVMe hook.
- **Natural preemption points:** the verifier guarantees clean state at helper-call boundaries.
- **Immutability/provenance:** a variable's history is immutable → trace it to the producing step.
- **Determinism:** training is deterministic → make storage proactive.
- **Orthogonality:** the Rx ring entangles two producer/consumer structures → split it.
- **Decomposition:** separate safety (in the TCB) from liveness (outside it); separate untrusted brokers from servers.
- **Move a decision:** from fixed hardware to software; from kernel to user; from per-packet to per-chunk.
- **Right level of observation:** check at a lower level of abstraction (training invariants) instead of the noisy top level.
Validate the insight cheaply before building: a measurement (24-hour extent-stability run), a trace, or a short argument. Then **name** 1–3 abstractions (working-set alignment, metadata digest, Ensō Pipe, ESR, semisolate, tGraph) and reuse the names verbatim in intro, figures, design and evaluation. A name is a handle the PC can use in discussion.

### 2.6 Mechanism: challenges, not features
After stating the insight, write the 2–4 technical challenges that make it hard ("although the insight is simple, it is challenging to implement in practice") and give each a mechanism. This forces the design section into challenge → strawman → mechanism → corner cases, and lets the intro carry a "challenge → solution" map. Separate **mechanism from policy** or **control plane from data plane** where possible; reviewers read it as the reason the system can generalize and scale.

### 2.7 Scope as a design principle
Turn restrictions into principles instead of confessions: XRP's "one file at a time, stable data structures, user-managed caches, slow-path fallback"; Omniglot's explicit strong/weak runtime classification; Semisolates' "everyday mistakes, not adversaries". State assumptions and what is out of scope before the reviewer finds them.

### 2.8 Evidence design (before drafting prose)
Write the evaluation matrix early: each RQ ↔ claim ↔ baseline ↔ workload ↔ metric ↔ figure. Include at least: end-to-end vs. strongest baseline; ablation per named insight; sensitivity/scale/failure; overhead and idle-case cost; and one place where the system does not win. If a claim has no experiment, either run it or delete the claim.

## 3. Turning engineering into an insight

Many drafts begin as "we built X, and it is faster". To lift the idea:
1. List the optimizations. For each, ask what *assumption in the old design* it removes. Optimizations that remove the same assumption share one insight; the shared assumption is your mismatch.
2. Ask "what would have to be true of the workload/hardware for this to work?" That condition is often the insight (stable files, deterministic training, small active set, few instructions between syscalls).
3. Ask "what does this make possible that was impossible, not merely faster?" That is the contribution sentence.
4. Ask "which optimization could be removed without losing the headline result?" Cut it or move it to implementation; a long list of tricks reads as engineering.
5. Find the smallest example that shows the old design failing and the new one succeeding. That is the running example.
6. Check generality: can the same abstraction carry two or three other uses (Ensō carried packets, messages and bytestreams; UCCL carried multipath, congestion control and retransmission as case studies)?

## 4. Paper archetypes and what each must prove

| Archetype | Core claim | Must show | Typical structure tell |
|---|---|---|---|
| New mechanism/system | A design removes a measured wall | measured wall; mechanism per challenge; strong baselines; ablation | 2–4 numbered RQs; microbenchmarks then apps |
| New interface/abstraction | A better abstraction fits a changed world | the old interface's cost; the abstraction covers several uses; compatibility/porting story | compatibility goals (DG1–3); LoC to port |
| Verification/proof | A hard property can be proved with tractable effort | spec with plain-English reading; threat/assumption list; TCB; effort numbers; a real bug found | running example; proof/code ratio; trusted-code table |
| Testing/bug finding | An oracle finds bugs others miss | why prior oracles miss a real bug; many confirmed bugs on mature targets; false-positive discussion | bug tables; same-budget baseline comparison |
| Measurement/experience (operational) | Production reality differs from assumptions; lessons transfer | scale and duration; incidents; what could not be shared; lessons and reversals | per-bottleneck sections; "What If?"; lessons list |
| Co-design across layers | Layers must be designed together | what each layer assumed; interface between them; hardware/software split | control/data path split; extensibility case studies |

2026 introduced an explicit "Operational Systems" flavor (about 17 titles). For those, motivation is the production system's scale and history, headline numbers are GPU-hours, machines, MFU or carbon, evaluation relies on production data and case studies, and a lessons section is expected.

## 5. Diagnostic questions and upgrade moves

Ask these when an idea feels weak. Each has an upgrade.

| Symptom | Question to ask the author | Upgrade move |
|---|---|---|
| "Bag of optimizations" | Which assumption in the old design does each one remove? | Group by assumption; elevate one insight; demote the rest to implementation |
| No visible wall | What measurement would show the legacy design failing? | Run profile/trace/microbenchmark; make it Figure 1 |
| Prior work "doesn't handle X" | Mechanistically why not? Could a one-line fix do it? | Write the strawman and kill it with a number or argument |
| Insight is a restatement of the system | Can you say it without naming the system? | Reduce to an observation about workload/hardware/invariant |
| Insight not validated | What evidence beyond your system supports it? | Add a trace study or microbenchmark before the design |
| Over-claiming ("general", "scalable") | At what scale/workload/hardware was it tested? | State the tested regime; move the rest to Discussion with a reason |
| No named abstraction | What would a PC member call it in the meeting? | Coin a name and reuse it everywhere |
| Design is a feature list | What challenge does each section solve? | Restructure as challenge → strawman → mechanism → corner cases |
| Evaluation is end-to-end only | Which claim does each experiment support? | Add ablation per insight, sensitivity, overhead, and one regime where it loses |
| Baselines weak | Who would a skeptical reviewer pick? | Add the strongest published system plus an intermediate "your system minus the idea" |
| Missing limits | What would break it? | Write a specific bounded limitations paragraph (numbers where possible) |
| Experience paper that reads like a feature list | What did production teach that a lab would not? | Add what changed over time, what failed, lessons as imperatives, what cannot be shared |

When the user's evidence is missing (no ablation, no baseline), do not invent results. Write the section with `[TODO-EXP: <what to run and what outcome would support the claim>]` placeholders and say what the reviewer will ask.

## 6. Anti-patterns seen as the opposite of the corpus
- Opening with "X is important" instead of a mismatch.
- Chronological "we tried A, then B, then C".
- Prior work dismissed in adjectives rather than mechanisms.
- Insight placed in §4 instead of the intro.
- A contribution list of features instead of testable claims (a good list mixes a concept, an artifact and evidence).
- Hiding limitations until the reviewer finds them; or listing limitations that are really out-of-scope design choices without explaining why they are reasonable.
- Evaluation chosen to flatter: weak baselines, one workload, no overhead, no regime where the system loses.
