# From Idea to OSDI Paper: Tiered KV Store + Load-Aware Scheduling for Long-Context LLM Serving

> System name used below: **StrataKV** (placeholder, rename freely). Numbers in `[brackets]` are placeholders to be filled by experiments. The only real numbers are yours: 2.1x goodput at a 2 s TTFT SLO, 3.4x lower p99 TTFT, 8xH100, vLLM base, ~4k LoC Python/C++, long-document QA trace.

---

## 0. Candid assessment first

**What you have:** a plausible, timely problem, a working prototype, and two headline numbers. **What a PC will say today:**

1. "Tiered KV caching (HBM->DRAM->SSD) is known": AttentionStore/CachedAttention, Mooncake, LMCache, SGLang HiCache, and vLLM's CPU offload connectors all exist. Novelty must come from the *scheduler co-design* and a crisp insight, not from the tiers.
2. "No ablations": 2.1x could come from the tiers alone, the scheduler alone, or a baseline that is simply weak (vLLM without prefix caching or offload). Without ablations and strong baselines the paper is not reviewable.
3. "One trace, one node": you need more than one workload and some scaling or sensitivity story.
4. The two mechanisms, "load-latency-aware" and "waiting-on-same-context-aware" scheduling, must be shown to be *necessary*, not incidental.

**Must-do before submission (priority order):**
1. Strong baselines: vLLM + prefix caching (HBM only), vLLM + CPU offload connector, LMCache, SGLang HiCache (radix tree plus hierarchical cache), Mooncake-style store if feasible. Without these the 2.1x claim is not credible.
2. Ablation ladder: HBM-only -> +DRAM -> +NVMe -> +load-aware scheduling -> +coalescing of waiters. Plus a naive scheduler on the full tiered store.
3. Two or more additional workloads (multi-turn chat, agent/RAG with shared system and tool prefixes, code assistant over a repo) and one non-QA long-document variant.
4. Breakdown of where TTFT goes (queueing, load, prefill, compute) and why p99 improves by more than goodput does.
5. Sensitivity: SLO tightness, context-length distribution, sharing degree (Zipf skew), DRAM and NVMe capacity, PCIe/NVMe bandwidth.
6. Correctness: output equivalence (bit-exact with the same prefix KV) and overhead when there is no sharing (the "do no harm" result).
7. Optional but strong: multi-node or a cluster-level discussion, and a model-size sweep (e.g. 8B, 70B, MoE).

**Claims to avoid until proven:** "generalizes to all LLM serving", "NVMe is as good as DRAM", any claim of optimality. Do not claim novelty for the tiered store itself.

---

## 1. Paper Blueprint

### 1.1 The tension (one sentence each)

- **Core tension:** Reusing a long context's KV cache is far cheaper than recomputing it (prefill is compute-bound and roughly quadratic or linear-with-large-constant in length), yet the only tier fast enough to be used directly, GPU HBM, is too small to hold the working set of shared long contexts. Moving to larger, slower tiers turns *cache hits into latency liabilities*: loading a 100K-token context from NVMe can take longer than the SLO budget permits, or longer than recomputing it.
- **Secondary tension:** Many concurrent requests want the *same* context. Serving them independently either duplicates loads (bandwidth waste) or serializes them behind one load (head-of-line blocking), and the scheduler, which is oblivious to both, makes the wrong choice either way.
- **Framing for the intro:** "A cache hit is no longer free: its value depends on where the bytes are, who else is waiting for them, and how much SLO slack remains."

### 1.2 Strawmen (each must fail for a *specific, measurable* reason)

| # | Strawman | Why it is tempting | Why it fails (to be demonstrated in Section 2 motivation) |
|---|----------|--------------------|-----------------------------------------------------------|
| S1 | **HBM-only prefix caching (vLLM APC / radix tree)** | Zero extra machinery, already in the engine | Working set of long documents >> HBM; LRU eviction thrashes under interleaved long contexts; hit rate collapses -> recompute prefill at tens of thousands of tokens `[x]%` hit rate vs. `[y]%` with infinite cache |
| S2 | **Bigger cache via offload, cache-oblivious scheduler (FCFS + blind swap-in)** | Just add DRAM/NVMe behind the same engine | Hits become slow: loads are synchronous or compete with decode for PCIe; FCFS lets a request stall on a slow NVMe load while others with HBM-resident contexts wait behind it -> HOL blocking; p99 TTFT may be *worse* than recompute |
| S3 | **Always load if cached ("hit = good")** | Simple policy | Loading from NVMe at `[B]` GB/s for a `[N]`-token KV (~`[X]` GB for model M) can exceed the time to recompute on idle GPUs; for short prefixes recompute wins. Needs a per-request load-vs-recompute decision |
| S4 | **Affinity routing / session pinning only** | Used in cluster routers (e.g. prefix-aware routing) | Does not address intra-node capacity or load latency; skews load; says nothing about duplicate waiters on one node |
| S5 | **Deduplicate waiters by naive request batching/queue grouping** | Natural way to share a load | Grouping by context ignores SLO slack: a group head with loose SLO delays tight-SLO members, or group formation delays everyone |

You need an experiment per strawman (S1, S2, S3 are the minimum) in the motivation section, plus the ablation ladder in evaluation.

### 1.3 Key insights (the "aha" statements; pick 2, keep them falsifiable)

1. **Insight A: "Treat a cache hit as an I/O operation with a cost, not a boolean."** The right decision for each request is a *per-request choice among {use HBM copy, load from DRAM, load from NVMe, partially load + recompute the tail, recompute}*, driven by (tier bandwidth, queue state of the transfer path, remaining SLO slack, GPU prefill availability). Loads can also be overlapped with other requests' compute and with layer-wise pipelining, so the *scheduler* (not the store) determines whether a hit pays off.
2. **Insight B: "Concurrent demand for the same context is a scheduling signal, not just a sharing opportunity."** If k requests are waiting on the same context, one load amortizes over k requests, so (i) the load should be prioritized in proportion to its fan-out and tightest deadline, (ii) the context's residency in HBM should be pinned/prefetched while waiters exist, and (iii) the eviction decision should look at *pending demand*, not only past recency (LRU is backward-looking; the wait queue is a forward-looking oracle that is free).

*One-line synthesis:* **"The wait queue is the best predictor of the cache's future; use it to both schedule loads and decide residency."**

### 1.4 Challenges -> Mechanisms

| Challenge | Why hard | Mechanism | Evidence needed |
|-----------|----------|-----------|-----------------|
| **C1. Hits have heterogeneous, unpredictable latency** (tier, contention on PCIe/NVMe queues, size) | Scheduler needs to estimate time-to-ready for each request; mistakes cause SLO misses | **Load-latency model + cost-based admission**: per-tier bandwidth profiler with queue-aware completion-time estimator; per-request decision (load / partial load + recompute / recompute) minimizing predicted TTFT subject to SLO | Estimator error CDF; ablation with oracle and with constant-latency assumption |
| **C2. Loads interfere with running decode/prefill** (PCIe/HBM bandwidth, GPU memory for staging) | Naively overlapping hurts TPOT of in-flight requests | **Asynchronous, layer-wise pipelined loading with bandwidth reservation** and dedicated staging buffers; copy engines separated from compute streams (C++ part) | TPOT impact of loading on/off; overlap efficiency |
| **C3. Many requests want the same context at once** | Duplicate loads waste bandwidth; serial loads cause HOL blocking | **Waiter coalescing**: single in-flight load per context; waiters attach to it; SLO-aware ordering (earliest effective deadline, weighted by fan-out) | Duplicate-load bytes saved; p99 with/without coalescing across sharing skew |
| **C4. Eviction policy is blind to future demand** | LRU evicts a context just before the next waiter arrives, or demotes a hot one to NVMe | **Demand-aware residency**: pin/prefetch contexts with pending waiters, rank eviction by (waiters, reload cost, size), cascade demotion HBM->DRAM->NVMe | Hit-rate per tier; comparison to LRU, LFU, cost-aware (GDSF-like) and Belady oracle |
| **C5. Metadata and block management at scale** (page-granular KV, long contexts -> many blocks, three tiers) | Fragmentation, index overhead, crash/restart | **Chunked, content-addressed KV with a hierarchical index**, large I/O units for NVMe (e.g. multi-MB chunks), write-back off the critical path | Index memory overhead, NVMe write amplification, restart recovery |
| **C6. Not hurting the no-sharing case** | Extra machinery could add overhead | Fast-path bypass; bounded scheduler cost | Overhead on a zero-sharing workload (<`[x]`%) |

Add if relevant: **C7. Consistency with model/LoRA/version changes** (cache key includes model, tokenizer, position encoding, adapter id).

### 1.5 Contributions (final list for the intro)

1. Characterization showing that long-context, shared-prefix workloads thrash HBM-only caches and that naive tiering converts hits into latency liabilities.
2. StrataKV: a tiered KV store with a cache-load-latency-aware scheduler and demand-aware residency/coalescing.
3. Implementation on vLLM (~4k LoC) and evaluation on 8xH100 showing 2.1x goodput at 2 s TTFT SLO and 3.4x lower p99 TTFT, with ablations isolating each mechanism.

---

## 2. Title options

1. **StrataKV: Load-Aware Scheduling over Tiered KV Caches for Long-Context LLM Serving** (recommended)
2. Cache Hits Are Not Free: Latency-Aware Tiered KV Management for Long-Context LLM Serving
3. Scheduling the Cache: Using the Wait Queue to Manage Tiered KV Storage for LLM Serving

Pick (1) or (2). (2) is more memorable; (1) is safer and searchable.

---

## 3. Abstract (full draft)

Long-context LLM applications such as document question answering, retrieval-augmented generation, and agents repeatedly issue requests that share very long prefixes. Reusing the key-value (KV) cache of those prefixes avoids expensive prefill, but serving engines keep KV caches in GPU high-bandwidth memory (HBM), which is far too small to hold the working set. As a result, concurrent long-context requests constantly evict each other's caches and the engine recomputes prefill that it has already done. Simply extending the cache to CPU DRAM and NVMe is not enough: a hit in a slower tier is no longer free, since loading a long context can consume a large fraction of the latency budget, compete with running requests for PCIe bandwidth, and, when scheduled obliviously, block requests whose contexts are already resident behind slow loads.

We present StrataKV, a tiered KV store for LLM serving (HBM, DRAM, NVMe) co-designed with the request scheduler. StrataKV is built on two ideas. First, it treats a cache hit as an I/O operation with a predictable cost: a load-latency model estimates time-to-ready per tier and per request, and the scheduler chooses, for each request, between loading, partially loading and recomputing the tail, or recomputing, so as to meet its TTFT deadline, while layer-wise asynchronous loading hides transfers behind computation. Second, it uses the waiting queue as a forward-looking signal: requests that wait on the same context are coalesced onto a single load, prioritized by fan-out and deadline, and contexts with pending waiters are pinned or prefetched and ranked in eviction decisions, instead of relying on recency alone.

We implement StrataKV in about 4,000 lines of Python and C++ on top of vLLM. On a single 8xH100 node with a long-document QA trace, StrataKV achieves 2.1x higher goodput under a 2-second TTFT SLO and reduces p99 TTFT by 3.4x relative to `[strongest baseline]`. `[Ablations show that the tiered store alone contributes X, load-aware scheduling Y, and coalescing Z; StrataKV adds less than W% overhead when there is no sharing; results hold across N workloads and M models.]`

---

## 4. Introduction (full draft)

**P1. Context.**
Large language models are increasingly used over long inputs: a user asks many questions about the same 100-page contract, an agent re-reads the same repository and tool descriptions at every step, and a retrieval pipeline stuffs the same popular documents into many prompts. In all of these, requests share very long prefixes. Because prefill over a long context is expensive, taking seconds of GPU time for a 100K-token input on a large model, and because the time to first token (TTFT) is the metric users feel, reusing the KV cache computed for a shared prefix is among the most effective optimizations available to a serving system.

**P2. The problem.**
Current engines, such as vLLM and SGLang, keep reusable KV caches in GPU HBM, in the same pool that holds the KV state of running requests. This pool is small relative to the demand: a single 128K-token context of a 70B-class model occupies `[X]` GB of KV state, so a node holds only a handful of long contexts at once. When requests over many different long documents interleave, they continuously evict each other's caches; by the time a follow-up question arrives, its context has been dropped and the engine recomputes the prefill it has already done. In our long-document QA trace, an HBM-only prefix cache achieves a hit rate of only `[x]%`, whereas an unbounded cache would achieve `[y]%` (Section 2).

**P3. The obvious fix and why it is not enough.**
The natural response is to extend the cache hierarchy to the much larger CPU DRAM and NVMe on the same server, and indeed several systems offload KV state to host memory or disk [AttentionStore, LMCache, Mooncake, HiCache]. But we find that capacity is only half of the problem. In a tiered hierarchy, a cache hit is no longer free. Loading a long context from NVMe can take `[a]`-`[b]` seconds, which can approach or exceed the 2-second SLO, compete with running requests for PCIe bandwidth, and in some cases take longer than simply recomputing the prefix. A scheduler that is unaware of this converts hits into latency liabilities: it admits a request whose load will take 1.5 s ahead of requests whose contexts are already in HBM, and it issues the same load repeatedly for several requests that wait on the same context. We show that naive tiering with a first-come-first-served scheduler improves hit rate but yields only `[x]x` goodput and can even *worsen* p99 TTFT (Section 2).

**P4. Key insights.**
Our key observation is that making tiered KV caching work is a *scheduling* problem as much as a *storage* problem, and that two pieces of information that the engine already has but does not use are decisive. First, a hit has a cost that depends on the tier where the context resides, the state of the transfer path, and the remaining SLO slack, so whether and how to use a hit should be decided per request and not assumed. Second, the queue of waiting requests tells us what the cache will be asked for in the near future: if several requests wait on the same context, a single load serves all of them, and that context should be loaded first, kept resident, and protected from eviction. Recency-based policies like LRU only look backward; the wait queue looks forward at no cost.

**P5. Our approach.**
We present StrataKV, a tiered KV store (HBM, DRAM, NVMe) co-designed with the scheduler of an LLM serving engine. StrataKV has three components. (1) A *load-latency-aware scheduler* maintains a bandwidth- and queue-aware model of each tier and, for each request, chooses between loading the cached prefix, loading part of it and recomputing the rest, or recomputing entirely, to minimize predicted TTFT within its deadline; layer-wise asynchronous loads with reserved bandwidth overlap transfers with computation and protect in-flight decode. (2) *Waiter coalescing* ensures that at most one load per context is in flight, attaches all waiting requests to it, and orders loads by effective deadline weighted by fan-out. (3) *Demand-aware residency* pins or prefetches contexts with pending waiters and ranks eviction and demotion candidates by pending demand and reload cost, rather than by recency alone. A chunked, content-addressed index with large NVMe I/O units keeps metadata overhead and write amplification low.

**P6. Challenges (brief).**
Realizing this design raises several challenges: predicting load completion times under contention (C1), preventing loads from interfering with running requests (C2), coalescing waiters without delaying tight-deadline requests (C3), and doing all of this without adding overhead where there is no sharing (C6). Section 4 describes how we address each.

**P7. Results.**
We implement StrataKV in about 4,000 lines of Python and C++ on vLLM and evaluate it on a single 8xH100 node with a long-document QA trace `[plus workloads W2, W3]`. StrataKV delivers 2.1x higher goodput at a 2-second TTFT SLO and 3.4x lower p99 TTFT than `[strongest baseline]`. `[Ablations show that ... ; StrataKV's gains grow with context length and sharing skew; with no sharing the overhead is below W%; the load-latency model has median error of E%.]`

**P8. Contributions.**
- A characterization showing that HBM-only caching thrashes on long shared contexts and that naive tiering turns cache hits into latency liabilities.
- The design of StrataKV: load-latency-aware scheduling, waiter coalescing, and demand-aware residency over a three-tier KV store.
- An implementation on vLLM and an evaluation on `[N]` workloads and `[M]` models showing 2.1x goodput and 3.4x lower p99 TTFT, with ablations isolating each mechanism.

*Writing notes:* the intro must contain the real motivation measurements (hit rate, load time vs recompute time, naive-tiering result). Draft them as figure 1 (bar chart: goodput of S1, S2, S3, StrataKV) and figure 2 (TTFT breakdown). Keep the "related work distinction" crisp: prior tiered stores focus on storage and eviction; we focus on scheduling under load latency and shared demand.

---

## 5. Evaluation Plan

### 5.1 Setup

- **Hardware:** 8xH100 node (state PCIe gen, DRAM size, NVMe model/count/bandwidth). Report the measured per-tier bandwidth.
- **Models:** `[Llama-3.1-8B, Llama-3.1-70B (TP=8 or TP=4)], [one MoE, e.g., Mixtral/Qwen-MoE]`, context lengths up to 128K. Include GQA vs MHA to vary KV size per token.
- **Workloads:**
  1. W1: long-document QA trace (existing); describe construction (documents, questions per doc, arrival process, length distribution).
  2. W2: multi-turn conversation with long history (e.g., ShareGPT-style extended or real trace).
  3. W3: RAG/agent with shared system and tool prefixes plus popular-document skew.
  4. W4: zero-sharing control (to measure overhead).
  5. Synthetic generator for sweeps: number of distinct contexts, Zipf skew, context length, arrival burstiness.
- **Metrics:** goodput (requests/s meeting the TTFT SLO, and TPOT SLO as secondary), p50/p99 TTFT, TPOT, hit rate per tier, bytes moved per tier, GPU utilization, SLO attainment curves.
- **Baselines:**
  - B1: vLLM (no prefix caching)
  - B2: vLLM + automatic prefix caching (HBM only)
  - B3: vLLM + CPU offload (native KV connector)
  - B4: LMCache (+ vLLM) with DRAM and disk backends
  - B5: SGLang with HiCache/RadixAttention
  - B6: Mooncake-style / AttentionStore-style store (reimplemented on the same base if the artifact is unavailable; state this)
  - B7 (ablation baselines): naive tiering + FCFS; tiering + LRU only
  - Give all baselines the *same* total memory budget and tune each fairly (report the tuning).
- **Fairness checklist:** same model, same kernels, same batch/chunked-prefill settings, warm vs cold cache protocol stated, identical traces and random seeds, report confidence intervals over >=3 runs.

### 5.2 Research questions and experiments

| RQ | Question | Experiment | Expected result / claim |
|----|----------|-----------|-------------------------|
| **RQ1** | Does StrataKV improve end-to-end goodput and tail TTFT over state-of-the-art systems? | W1-W3, all baselines, sweep request rate; goodput at 2 s SLO; also at 1 s, 5 s | 2.1x goodput, 3.4x p99 TTFT (W1) and consistent gains across workloads and models |
| **RQ2** | Where do the gains come from? (ablation) | Ladder: HBM -> +DRAM -> +NVMe -> +load-aware sched -> +coalescing -> +demand-aware residency; also remove-one-component variants | Each mechanism contributes materially; scheduler and coalescing account for gains beyond tiering alone. *If the tiers explain most of the gain, reframe the paper.* |
| **RQ3** | Is load-latency awareness necessary? Does the cost model decide correctly? | Compare: always-load, always-recompute, threshold, cost-model, oracle; estimator error CDF; vary SSD bandwidth and context length | Cost model near oracle; always-load degrades on slow tier/short context; crossover point identified |
| **RQ4** | How much does waiter coalescing and demand-aware residency help as a function of sharing? | Sweep Zipf skew, concurrent waiters k, burstiness; compare LRU/LFU/GDSF/Belady and demand-aware | Gains grow with skew and concurrency; demand-aware approaches Belady; no loss at k=1 |
| **RQ5** | Does loading interfere with running requests? | TPOT/ITL of decode with loading on/off; PCIe utilization; layer-wise pipeline vs synchronous | Limited TPOT regression (<`[x]`%); pipeline hides `[y]`% of load time |
| **RQ6** | How does it behave across hardware and workload parameters? (sensitivity) | Vary DRAM/NVMe capacity, NVMe count/bandwidth, context length (8K-128K), model size, SLO tightness | Gains are robust; characterize regimes where benefit shrinks (short contexts, tiny working set, fast recompute) |
| **RQ7** | What is the overhead and cost when sharing is absent or tiers are unused? | W4 zero-sharing; scheduler CPU time per step; index memory; NVMe write volume/endurance | <`[x]`% throughput loss; index memory `[y]` MB/TB; bounded write amplification |
| **RQ8** | Is it correct and robust? | Output equivalence vs recompute (token-exact under greedy); fault injection / restart recovery; eviction under pressure | Identical outputs; recovers cache or safely falls back to recompute |
| **RQ9 (optional)** | Does it scale beyond one node? | Multi-node with prefix-aware router; show that it composes | Composes with cluster routing; discuss limits |

### 5.3 Motivation experiments (put in Section 2, not Section 6)

- M1: hit rate vs. cache size (HBM-only vs infinite) on W1 -> shows thrashing (S1).
- M2: load time per tier vs recompute time vs context length -> crossover (S3).
- M3: naive tiering + FCFS: goodput and p99 vs StrataKV; HOL blocking timeline; duplicate load bytes (S2).
- M4: distribution of concurrent waiters per context in the trace (justifies Insight B).

### 5.4 Figures and tables plan

1. Fig 1: Teaser: goodput vs SLO for B2, B4, B5, naive tiering, StrataKV.
2. Fig 2: Hit rate and TTFT vs cache size (motivation).
3. Fig 3: Load vs recompute time crossover.
4. Fig 4: Architecture; Fig 5: request lifecycle and scheduler decision flow.
5. Fig 6: Goodput vs request rate, multiple workloads and models (main result).
6. Fig 7: Ablation ladder (stacked bars).
7. Fig 8: Cost-model accuracy and decision quality.
8. Fig 9: Sensitivity heatmaps (skew x capacity, length x bandwidth).
9. Table: overhead and zero-sharing results; Table: baseline configuration.

### 5.5 Threats and honest limitations to include

- Single-node evaluation; cluster routing is complementary.
- Benefits depend on sharing and context length; describe the regime where StrataKV does not help.
- Exact prefix reuse only (no non-prefix reuse such as CacheBlend); position this as orthogonal.
- NVMe endurance and write amplification.
- Trace realism: justify with public traces (e.g., Mooncake/Kimi trace, Azure LLM traces if applicable) in addition to synthetic.

### 5.6 Suggested timeline

1. Week 1: baselines (LMCache, HiCache, vLLM offload) running on the same trace; motivation experiments.
2. Week 2: ablation ladder and component-removal variants; fix whatever the ablations reveal.
3. Week 3: extra workloads/models, sensitivity sweeps, overhead and correctness.
4. Week 4: writing, figures, internal review (red-team the claims: "is it just tiering?").

---

## 6. Open questions for you

1. What are the baselines your 2.1x and 3.4x were measured against? (If it is plain vLLM without prefix caching, the numbers will shrink against stronger baselines.)
2. Which model, context lengths, and trace? Are the sharing patterns from a public trace?
3. Does the scheduler change request *ordering*, *admission*, or both? Does it support partial load + recompute today?
4. What fraction of the benefit comes from NVMe vs DRAM? (Determines whether NVMe is a main contribution or an extension.)
