# Cairn (working name): from idea to OSDI paper blueprint

**Classification.** Mode A (idea + prototype + rough numbers → blueprint and draft). Track: `ml_llm_systems`, with a `storage_db` flavor (tiered cache). Archetype: new mechanism with a cross-layer flavor (cache hierarchy co-designed with the request scheduler).
**Assumptions (change me if wrong).** (1) "Goodput" means the maximum request rate at which a target fraction of requests meet the 2 s TTFT SLO, and the 90% attainment target is a placeholder. (2) The 2.1× and 3.4× numbers are measured against stock vLLM, possibly with prefix caching. I do not know which configuration. (3) The scheduler's design details (below) are my reconstruction from your one-line description, so correct them to match the prototype. (4) The name "Cairn" is a placeholder (not found in the OSDI '22–'26 catalog).

> [!CAUTION]
> **Novelty blocker to resolve before anything else.** The OSDI '26 catalog contains **Strata: Hierarchical Context Caching for Long Context Language Model Serving** (`osdi26-xie-zhiqiang`). Its abstract describes hierarchical caching across GPU HBM, CPU memory and SSD, and a cache-aware scheduler that accounts for cache-loading latency and for "delay hits" (concurrent requests for the same context during a miss). It reports being deployed in production and built on SGLang. That is very close to your idea as described ("tiered HBM→DRAM→NVMe store" plus "scheduler aware of cache-load latency and of concurrent requests waiting on the same context"). A reviewer who knows it will ask "what is new relative to Strata?" in the first paragraph of the review. §0 below sets out how to position against it. I read only its abstract, so run `scripts/search_osdi_corpus.py --fetch-fulltext osdi26-xie-zhiqiang` and read the full text before you commit to a claim. Related catalog entries to read as well: ECHO (`osdi26-liu-guangda`, KV offloading for sparse attention), DirectKV (`osdi26-luo`, zero-copy offload on GH200-class hardware), InfiniGen (`osdi24-lee`), and LMetric (`osdi26-zhang-dingyan`, KV-aware request scheduling). Systems outside the catalog (for example LMCache, Mooncake, SGLang's hierarchical cache, AttentionStore/CachedAttention) are `[TODO-FACT: verify before citing]`.

---

## 0. How to position against Strata (decision needed from you)

| Option | When it is true | What the paper becomes |
|---|---|---|
| **A. Concurrent or independent work** | Your prototype predates Strata's publication and the designs really differ | Cite it as concurrent work, still head-to-head if its code or a faithful reimplementation is available. Your delta must be a *different* insight, not a rediscovery. |
| **B. Different insight, same setting** | You can show a mechanism Strata lacks, for example waiter-aware *eviction and placement* (not only scheduling), or a cost model that decides recompute vs. reload per tier | Re-center the paper on that mechanism and make the strawman "Strata-style scheduling alone" explicit, with an ablation that isolates your piece. |
| **C. Different system regime** | You can show that your approach works where Strata's does not: for example a stock vLLM base, a small engineering delta (~4k LoC), or eviction thrashing under many *long* shared contexts | Make the measurement study the contribution (characterize eviction contention in long-document QA), with the system as proof. This is a weaker but honest framing. |
| **D. Strata already covers it** | After reading, the delta is only "implemented on vLLM" | Not an OSDI paper as is. Retarget (workshop or a different venue) or find a new problem. |

The blueprint below is written for Option B/C (the unique part is the interaction of eviction/placement with context convoys). It will need revising once you read Strata.

---

## 1. Blueprint (the reasoning scaffold)

### 1.1 Mismatch and tension
- **Mismatch.** KV-cache management in serving engines (vLLM-style) assumes that a context's KV state lives in HBM, so cache management means *eviction*, and a miss costs *recomputation*. Long-document workloads now send many requests over the same long contexts. Each context's KV state is large enough that a few contexts fill HBM and evict one another.
- **Tension.** *Today you can have either high prefix reuse or low TTFT under load, but not both, because the cache hierarchy and the scheduler are decoupled:* HBM-only caching loses reuse to eviction, while adding slower tiers turns each miss into a variable-latency load that a cache-oblivious scheduler neither hides nor shares across requests.

### 1.2 Hook (the wall must be visible; you have not measured it yet)
You have end-to-end results, not the motivating measurement. Figure 1 should be the **TTFT breakdown on your long-document QA trace for vLLM with HBM-only prefix caching**, and Figure 2 should be the same breakdown for a naive tiered store with a cache-oblivious scheduler. Specify the experiment:

| Measurement | Setup | Wanted outcome (the claim it would support) |
|---|---|---|
| Reuse lost to eviction | Replay the trace on vLLM (HBM-only prefix caching), sweep request rate | `[TODO-EXP]` Fraction of reusable prefix tokens evicted before reuse is `[X%]`, rising with load |
| Cost of a miss | Per-context prefill time vs. reload time from DRAM and NVMe, over the trace's context-length distribution | `[TODO-EXP]` Reload is `[N×]` cheaper than recompute for contexts above `[L]` tokens (this justifies tiering) |
| Naive tiering still violates the SLO | vLLM + a tiered store with FIFO scheduling (cache-oblivious) | `[TODO-EXP]` p99 TTFT is dominated by `[load-induced head-of-line blocking]`, not by compute |
| How common are concurrent waiters | Count requests that arrive while their context is being loaded or computed | `[TODO-EXP]` `[Y%]` of requests arrive while a load of the same context is in flight (the duplicated work to eliminate) |

One-sentence takeaway to earn from Figure 1: *"Even with ample DRAM and NVMe, a cache-oblivious scheduler converts capacity into stalls: p99 TTFT is `[Z%]` load wait."* Do not publish this sentence until the experiment confirms it.

### 1.3 Strawmen (each rejected by mechanism, not by chronology)

| Strawman | Why someone would try it | Why it fails (mechanism; confirm with the experiment named) |
|---|---|---|
| **S1. Keep HBM-only, rely on prefix caching and recompute** | It is the default in vLLM and needs no new code | Long shared contexts evict one another; every eviction forces a prefill whose cost grows with context length. Reuse is capped by HBM capacity, not by workload locality. *Test:* Figure 1 above. |
| **S2. Add DRAM/NVMe tiers under a cache-oblivious scheduler** | Cheapest way to get capacity; a connector under the engine | A load has tier-dependent, queue-dependent latency. If the scheduler admits a request whose KV is still loading, its prefill slot idles (or other requests queue behind it), and the TTFT tail grows with load latency. *Test:* naive-tiering row above. |
| **S3. Route requests to the GPU holding the context (affinity), no sharing of loads** | Avoids duplicate residency and needs only a router | It does not remove the need to load a missed context; concurrent requests for it still each start a load or wait without coordination. On a single 8-GPU node it also creates hot-GPU skew. `[TODO-EXP: measure skew]` |
| **S4. A cache-aware scheduler only (no placement or eviction change)** *(include only if Option B/C)* | It is the Strata-style fix | Eviction still ignores who is waiting. It can demote a context that is about to be requested by queued requests. *Test:* ablation "scheduler without waiter-aware eviction." |

### 1.4 Insights (named; at most three)

| Name | One-sentence form | What it enables | How to validate |
|---|---|---|---|
| **Loads are schedulable work** (*load-as-work*) | A cache load has a predictable latency (tier bandwidth plus queue) and a deadline (the SLO), so the scheduler can plan it like compute, overlapping it with other requests' prefill and decode instead of stalling behind it. | A cost model for admission order, and slow tiers that hide behind useful work | `[TODO-EXP]` Predicted vs. measured load latency within `[±x%]` across tiers and load; ablation removing load-awareness |
| **Convoys** (*one load, many waiters*) | Requests waiting on the same context share one load and one residency, and the number of waiters is known to the scheduler before eviction. | Deduplicated loads; eviction that favors contexts with queued waiters | `[TODO-EXP]` Trace study of waiter counts; ablation without convoys |
| *(Optional, only if true)* **Reload-vs-recompute break-even** | For each context, compare tier-specific reload time with recompute time and pick the cheaper, per request. | Recompute-on-hit for short contexts, reload for long ones | `[TODO-FACT: do you implement this?]` |

### 1.5 Challenge → mechanism map
Reconstructed from your description. **Confirm each row against the code**, and replace guessed mechanisms with the real ones.

| Challenge created by the insight | Mechanism | Paper section | Corner cases / failure handling to state |
|---|---|---|---|
| **C1. Load latency is variable and tier-dependent and it stalls prefill** | *Load-latency-aware scheduler*: estimate per-request load completion time from tier bandwidth and queued transfers; admit requests whose KV is ready; overlap pending loads with prefill/decode of ready requests; prefetch for queued requests (lookahead) | §4.1 | Estimate error (fallback to recompute if a load misses its deadline); starvation of requests behind slow loads (aging bound); NVMe contention |
| **C2. Concurrent requests for the same context duplicate loads, or wait uncoordinated** | *Context convoys*: one in-flight load per context; later arrivals join the convoy; blocks pinned until all members have consumed them; convoys scheduled together to share blocks | §4.2 | Pin pressure (cap pinned bytes); a member cancels or times out; convoy that grows past HBM capacity |
| **C3. Shared long contexts evict each other across three tiers** | *Waiter-aware placement and eviction*: score = (recompute cost − reload cost from next tier) × (reuse expectation + queued waiters) / bytes; demote down the hierarchy rather than drop; promote on queued demand | §4.3 | Thrashing between tiers (hysteresis); tier full (drop policy); crash of the node (cache is soft state, requests recompute) `[TODO-FACT]` |
| **C4. Data path: HBM↔DRAM↔NVMe transfers must not steal compute** | `[TODO-FACT: what do the C++ parts do? async copy engine? layout? GPUDirect Storage?]` | §4.4 | Interference with decode kernels; PCIe contention across 8 GPUs sharing the node |

### 1.6 Assumptions, scope, and limitations to state yourself
- Single node, 8×H100, vLLM base; multi-node behavior is untested. Scope the claim to "single-node" and leave multi-node as a stated limitation, not a design claim.
- Cache is soft state (recompute is always correct), if that is true. Say so, since it makes failure handling trivial.
- Workload: one long-document QA trace. State what is not covered (chat, short-context, agent loops) and report that short-context performance is not hurt `[TODO-EXP]`.
- Where it should lose or tie: low load (everything fits in HBM), low reuse (no shared contexts), contexts so short that recompute beats reload. Report these regimes.

---

## 2. Title options
1. **Cairn: Load-Aware Scheduling over a Tiered KV Store for Long-Context LLM Serving** (recommended; states mechanism and setting)
2. **Cairn: Serving Shared Long Contexts from HBM, DRAM, and NVMe**
3. **Cairn: Taming Context Contention in Long-Context Serving with Tiered KV Stores**

---

## 3. Abstract (draft, ~200 words)

Abstract:

Long-document question answering sends many requests over the same tens of thousands of tokens of context `[TODO-FACT: context-length statistics of the trace]`, so serving engines reuse cached key-value (KV) state to skip prefill. Engines such as vLLM keep this state in GPU HBM, where long shared contexts evict one another, and each eviction forces either a recomputation or a reload from a slower tier `[TODO-EXP: X% of reusable prefix tokens evicted before reuse]`. Adding CPU DRAM and NVMe tiers recovers capacity, but a scheduler that ignores load latency stalls prefill behind slow loads, and lets requests that wait on the same missing context each pay for it independently. Our key insight is that a cache load is schedulable work with a predictable latency and many beneficiaries: the scheduler should plan loads against the SLO and group the requests that wait on one context into a single convoy. We present Cairn, a tiered KV store (HBM → DRAM → NVMe) with a load-latency-aware scheduler and convoy-aware eviction. Cairn is implemented on vLLM in about 4,000 lines of Python and C++. On a single 8×H100 node replaying a long-document QA trace, Cairn achieves 2.1× higher goodput at a 2-second TTFT SLO and 3.4× lower p99 TTFT than `[TODO-FACT: baseline name and configuration]`. `[TODO-EXP: ablation numbers per insight; comparison against Strata or a Strata-style baseline]`

*(Word count ≈ 215 including the TODO tags. Cut the context-length clause if the trace statistics are not ready.)*

---

## 4. Introduction (draft)

Long-context LLM applications reuse the same documents over and over. In long-document question answering, many users ask different questions about the same contract, codebase or report, and each question repeats a prompt prefix of tens of thousands of tokens `[TODO-FACT: trace statistics: number of distinct contexts, mean/median context length, reuse distribution, request rate]`. Serving engines exploit this reuse by caching the key-value (KV) state of a context and skipping its prefill on the next request, which is the difference between a first token in milliseconds and one that waits for the full prefill of the document. The engines that serve this traffic today, such as vLLM [cite], keep this cache in GPU HBM, shared with model weights and the KV state of running requests.

That design assumes the working set of reusable contexts fits in HBM, which long documents break. A single long context occupies `[TODO-FACT: GB per 32k-token context for the model used]` of KV state, so a handful of contexts fill the HBM that is left on an H100, and requests for different contexts evict each other's state. An evicted context must either be recomputed, at a prefill cost that grows with its length, or loaded from a slower tier. Figure 1 shows the consequence on our long-document QA trace: `[TODO-EXP: with HBM-only prefix caching, X% of reusable prefix tokens are evicted before reuse at the rate that reaches the 2 s TTFT SLO, and Y% of p99 TTFT is recomputation]`. Capacity, not workload locality, bounds reuse. Today a deployment gets either high reuse or low TTFT under load, not both, because the cache hierarchy and the request scheduler are designed separately.

The obvious fixes each fail for a mechanistic reason. *Relying on recompute* (S1) caps reuse at HBM capacity, as above. *Adding DRAM and NVMe tiers under an unchanged scheduler* (S2) trades recompute for loads whose latency depends on the tier and on queued transfers. When the scheduler admits a request whose KV state is still in flight, the request occupies the batch without progressing, or other requests queue behind it, so the TTFT tail now tracks load latency (Figure 2, `[TODO-EXP]`). 

*Routing requests to the GPU that holds their context* (S3) avoids duplicate residency, but it still has to load a missed context, and when several requests for that context arrive during the load, each starts or awaits it without coordination. In our trace `[Y%]` of requests arrive while a load of their context is in flight `[TODO-EXP]`. Recent systems also build hierarchical context caches `[cite Strata and others after verification]`. Section 2.3 explains what Cairn changes relative to them `[TODO: write after reading Strata's full text; this sentence is the one reviewers will test first]`.

Our key insight is that **a cache load is schedulable work, and its waiters are a shared resource.** A load has a latency that is predictable from the tier's bandwidth and the transfers already queued, and a deadline set by the TTFT SLO. The scheduler can therefore plan it: it can overlap the load with the prefill and decode of requests that are already ready, instead of stalling behind it. Requests waiting on the same context form a *convoy* that needs one load and one residency, and the scheduler knows the convoy's size before it chooses what to evict. We validated the first half by `[TODO-EXP: measuring load latency against the predicted value across tiers and load]` and the second by `[TODO-EXP: trace study of waiter counts]`.

We build these two ideas into Cairn, a tiered KV store (HBM → DRAM → NVMe) for vLLM with a scheduler that plans cache loads and convoys. Applying the insight creates three challenges. First, load latency varies by tier and by contention, so the scheduler needs a *load-latency-aware admission policy* that estimates when a request's KV state will be ready, admits ready requests first, overlaps pending loads with their work, and falls back to recomputation when a load would miss its deadline (§4.1). Second, concurrent requests for one context must not duplicate its load, so Cairn tracks *context convoys*: one in-flight load per context, with later arrivals joining it and blocks pinned until all members have consumed them (§4.2). Third, long shared contexts evict each other across three tiers, so Cairn's *waiter-aware placement* demotes rather than drops state, and ranks victims by the recompute cost of losing them, the reload cost from the next tier, and the number of queued waiters (§4.3). `[TODO-FACT: add one sentence on the data path (§4.4)]`

We implement Cairn on vLLM in about 4,000 lines of Python and C++ `[TODO-FACT: vLLM version, open-source plan]`. On a single 8×H100 node replaying a long-document QA trace, Cairn achieves 2.1× higher goodput at a 2-second TTFT SLO and 3.4× lower p99 TTFT than `[TODO-FACT: baseline]` (§6.2). `[TODO-EXP: ablations show that load-awareness contributes a%, convoys b% and waiter-aware eviction c% of the gain (§6.3); gains shrink to d% when the working set fits in HBM, and short-context performance changes by e% (§6.5)]`. This paper makes the following contributions:
- A characterization of eviction contention in long-document serving, showing that HBM-only caching loses `[X%]` of reusable prefix tokens and that a cache-oblivious scheduler over a tiered store leaves `[Z%]` of p99 TTFT as load wait (§2). `[TODO-EXP]`
- Two scheduling principles, *load-as-work* and *convoys*, and a waiter-aware placement policy built on them (§3–§4).
- Cairn, a tiered KV store with a load-latency-aware scheduler on vLLM, in about 4,000 lines of Python and C++ (§5).
- An evaluation on a single 8×H100 node showing 2.1× higher goodput at a 2 s TTFT SLO and 3.4× lower p99 TTFT, with ablations per insight and the regimes where the gain is small (§6). `[TODO-EXP]`

*(Intro word count: ~1,000 as written; it will land in the 1,100–1,450 target once the TODO slots are filled with numbers and the Strata paragraph is written.)*

---

## 5. Evaluation plan

### 5.1 Setup to specify exactly
- Testbed: 8×H100 (SXM or PCIe? `[TODO-FACT]`), host DRAM size, NVMe model/count and bandwidth, PCIe generation, CPU, OS, driver and CUDA versions.
- Model(s): `[TODO-FACT]`. Use at least two sizes or architectures (for example a GQA 7–8B and a 70B-class, with tensor parallelism stated), because KV size per token changes the break-even between reload and recompute.
- Workload: the long-document QA trace (dataset table: number of contexts, context-length distribution, reuse distribution, arrival process, question and answer lengths). Add at least one more workload: a multi-turn chat trace with growing prefixes, and a short-context trace to confirm no regression.
- Metrics (define in §2 and keep fixed): TTFT, p50/p99 TTFT, TPOT, SLO attainment, **goodput** (max rate at which ≥ `[90%]` of requests meet the 2 s TTFT SLO), hit rate per tier, bytes moved per tier.
- Baselines:
  1. **State of practice:** vLLM with automatic prefix caching, HBM only.
  2. **Strongest published:** a tiered baseline, for example vLLM + a KV connector with DRAM/SSD offload, and **Strata** (or a faithful reimplementation of its scheduler) `[TODO-FACT: availability]`. Without this baseline the claims will not be believed.
  3. **Cairn minus the idea:** the same tiered store with FIFO admission (cache-oblivious scheduler), the exact S2 strawman.
  4. **Idealized bounds:** infinite HBM (everything hits) and no caching, to show the gap to ideal and the recompute floor.

### 5.2 Evaluation matrix

| RQ | Claim it supports | Baselines | Workload | Metric | Figure/Table | What a negative result would mean |
|---|---|---|---|---|---|---|
| **RQ1.** How much does Cairn raise goodput and cut tail TTFT end to end? | Headline claim: 2.1× goodput at 2 s SLO, 3.4× lower p99 TTFT | vLLM prefix caching; vLLM + tiered connector; Strata-style; ideal | Long-document QA trace; chat trace | Goodput, p99 TTFT, SLO attainment vs. rate curves | Fig. 5 (curves), Tab. 3 | If the strongest tiered baseline matches Cairn, the paper has no contribution. Reposition (see §0). |
| **RQ2.** Is the benefit consistent across SLOs, models and context lengths? | Result is not an artifact of one SLO or model | Same | 1 s / 2 s / 5 s SLO; two models; context-length buckets | Goodput ratio | Fig. 6 | If gain only appears at 2 s, the headline was tuned. Report the SLO sweep honestly. |
| **RQ3.** Does load-latency-aware admission contribute, and how? | *Load-as-work* | Cairn with FIFO admission; Cairn with oracle load times | Long-doc QA | TTFT breakdown (queue/load/compute), goodput | Fig. 7 | If FIFO matches it, the insight is wrong, so drop it. If the oracle is much better, the cost model is the paper. |
| **RQ4.** Do convoys contribute? | *One load, many waiters* | Cairn without convoys | Trace slices sorted by waiter count | Duplicate-load bytes, p99 TTFT vs. waiters per context | Fig. 8 | Small gain implies waiters are rare in practice; then limit the claim to bursty workloads. |
| **RQ5.** Does waiter-aware eviction/placement beat LRU and simpler policies? | Waiter-aware placement | LRU; LFU; cost-only (no waiters); demote vs. drop | Working set 1×–`[N]`× HBM | Hit rate per tier, goodput | Fig. 9 | If LRU is within a few percent, remove §4.3 from the paper. |
| **RQ6.** How does the gain vary with load, reuse and working-set size? (**Where does Cairn lose?**) | Scope and honesty | vLLM prefix caching | Sweep rate, reuse, and working-set size; short-context trace | Goodput ratio, p99 | Fig. 10 | Expect ≈ 1× when the working set fits in HBM. Report the regime and the crossover. |
| **RQ7.** What does it cost? | Overheads are small | vLLM | Idle and light load; mixed short and long | Extra HBM, host DRAM, CPU cores, PCIe/NVMe bytes, short-request TTFT, scheduler time per step | Tab. 4 | If decode slows `[>x%]` from transfer interference, the data path needs fixing. |
| **RQ8.** Is the load-latency estimator accurate and how does failure behave? | Validity of the cost model; soft-state claim | n/a | Injected NVMe slowdowns; killed process; cold restart | Predicted vs. measured load latency; recovery time to steady TTFT | Fig. 11 | Large estimation error would push C1 toward reactive control. |

### 5.3 Experiments that are missing today (ranked by reviewer risk)
1. **Strata or equivalent tiered-cache baseline** (RQ1). Highest risk, since without it the headline is against weak baselines.
2. **Ablations** (RQ3–RQ5). You have none. A reviewer cannot tell which of the three ideas matters, and the paper's central claim (the named insights) is untested.
3. **Wall measurement** (§1.2). Figure 1 and 2 are missing.
4. **A second workload and model** (RQ2). One trace on one node invites "tuned to one trace".
5. **Overhead and short-context regression** (RQ7).
6. **A losing regime** (RQ6).

---

## 6. Reviewer risks (ranked by likelihood of rejection)
1. **Novelty vs. Strata and other tiered KV systems.** "The tiered store and cache-aware scheduler are known." *Answer:* head-to-head baseline plus an ablation proving a mechanism they lack (§0, §5.3 item 1).
2. **No ablations, so the insights are unproven.** The abstract names two insights and the evaluation cannot attribute the 2.1× to either (RQ3–RQ5).
3. **Baseline strength unspecified.** "2.1× over vLLM" is weak if vLLM ran without prefix caching or without a tiered connector. State the exact configuration.
4. **Single trace, single node, one model.** Generality of both the wall and the fix is untested. Bound the claim explicitly.
5. **The "predictable load latency" assumption** (insight 1) is untested under contention (RQ8).
6. **Engineering vs. insight.** 4k lines on vLLM can read as an engineering integration. The names *load-as-work* and *convoys*, plus the ablation, are what elevate it.
7. **A claim the numbers do not yet support:** "3.4× lower p99 TTFT". At what load? If measured at a load where the baseline is saturated, the ratio is inflated. Report p99 across the load sweep and state the operating point.

## 7. What to do next (ranked)
1. Read Strata in full (`python3 scripts/search_osdi_corpus.py --fetch-fulltext osdi26-xie-zhiqiang --out DIR`) and decide among Options A–D in §0.
2. Run the wall measurements in §1.2 and add Figures 1 and 2. They make the intro true.
3. Run the ablations (RQ3–RQ5) and the Strata-style baseline (RQ1).
4. Confirm the reconstructed mechanisms in §1.5 against the code, and fill the `[TODO-FACT]` slots (model, baseline, hardware, data path, trace statistics).
5. Add a second workload and model; add the overhead table and the regime where Cairn loses.
6. Then I can draft §2 (motivation), §3 (overview), and the design and evaluation sections.

## 8. Open questions
- What exactly is the baseline for 2.1× and 3.4× (vLLM version, prefix caching on or off, any connector)?
- Which model(s), context lengths and trace? Is the trace public or from production?
- What is in the C++ part (copy engine, storage I/O, layout)?
- Does the prototype predate Strata's publication, and is Strata's code available for comparison?
- Which OSDI deadline and page limit apply (check the current CFP for page limit, anonymity and artifact rules)?

*Note on the sources of this guidance: the structure follows the OSDI '22–'26 corpus study in the skill; the LLM-serving conventions (named tradeoff, TTFT/goodput vocabulary, strong baselines plus own-minus-idea variants) come from a small in-depth sample, so treat them as norms, not rules.*
