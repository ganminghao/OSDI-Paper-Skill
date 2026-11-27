# ECStore: Diagnosis and Rewrite (Abstract, Introduction, Background + Motivation)

## Part 1. Why the draft would not pass an OSDI PC

| # | Problem | Why a PC reviewer reacts badly |
|---|---------|--------------------------------|
| 1 | **Opening is a platitude.** "Distributed storage is very important in modern cloud" says nothing a reviewer doesn't already know. | The first sentence should state the specific problem. Here that is the cost of repair in erasure-coded clusters. |
| 2 | **No problem statement or quantified pain.** The draft has a solution ("a new code") but never says what is broken. Your strongest fact, that RS(10,4) repair moves 10x the lost data in your trace, is missing. | Reviewers judge importance by the size of the problem. Without a number, the work reads as a solution looking for a problem. |
| 3 | **The narrative is a development diary.** "We first tried replication… then Reed-Solomon… so we designed a new code." | This describes your path, not a design space. Reviewers want to know why the obvious alternatives fail, not what you tried first. The alternatives must also include the real competitors (LRC, regenerating/MSR codes such as Clay, Piggybacking/Hitchhiker-style codes), not only replication and RS. Replication and RS are straw men for a 2020s repair paper. |
| 4 | **No insight.** "Designed a new code" is a mechanism, not a key idea. The draft never says why the code works, or why the tradeoff between storage, repair traffic and read latency can be broken. | OSDI papers are accepted for a transferable insight. The draft needs one sentence that starts with "Our key observation is…". |
| 5 | **Vague, unfalsifiable claims.** "Highly scalable", "significantly faster", "novel". Scalability is claimed from 20 nodes. Faster at what: repair, read, write? | Every adjective must be replaced by a number, a baseline and a workload. |
| 6 | **The headline results are absent.** The draft omits 62% less repair bandwidth, 1.18x vs 1.4x storage, and degraded-read p99 within 8% of RS. | These are the paper's selling points. They also show an honest tradeoff, since there is a small degraded-read cost. |
| 7 | **No challenges.** Nothing says why a repair-efficient code is hard to build into a real system. | Reviewers ask "what is hard here?". Without challenges the work looks like a straightforward code swap. Candidates are degraded reads, tiered HDD/NVMe placement, failure-domain placement, and write and update paths. |
| 8 | **Weak or unsupported evaluation framing.** "Tested on 20 machines" gives no workloads, baselines, metrics or failure model. | Evaluation claims must map to the research questions the intro promises. |
| 9 | **Implementation detail is misplaced and underspecified.** "Implemented in Go" is not a contribution. | Put the implementation facts (11k lines of Go, 20 nodes, 25 GbE, HDD and NVMe tiers) in the evaluation setup, with the scale stated honestly. |
| 10 | **Roadmap paragraph is a placeholder.** "Section 2 is background…" is filler. | Replace it with an explicit contributions list. Most OSDI intros drop the section roadmap. |
| 11 | **Overlooked risks.** Reviewers will ask whether the 10x trace figure is representative, whether the 62% holds at larger scale, what happens under multi-failure, correlated failure or a slow node, and how the write and update path behaves. | These need to be answered in the paper, and flagged now in the placeholders below. |

**Facts to fix before submission.** Everything marked `[TODO]` in the rewrite is information I don't have and haven't invented.

- **The code itself.** The draft never says what it is. The intro needs one sentence on the mechanism. I have written the insight as a placeholder and you must replace it with the real one.
- **Trace provenance.** Say where the trace comes from, its size and its duration.
- **Baselines.** Name the baselines you compared against. I assume at least RS(10,4) and an LRC. If there is no LRC or Clay baseline, add one, because it is the first thing a reviewer will ask for.
- **Derived number.** 62% less bandwidth applied to RS(10,4)'s 10x gives about 3.8x the lost data. I use that in the text, but only if the 62% is measured against RS(10,4) on the same trace. Confirm it.
- **Storage savings.** 1.18x vs 1.4x is 16% less storage ((1.4 − 1.18)/1.4 ≈ 15.7%). Fine to quote.
- **Scale.** 20 nodes is small. Either add a simulation or analysis for larger scale, or drop "scalable" entirely. I dropped it.

---

## Part 2. Rewritten Abstract

> Erasure coding is how large storage clusters keep storage overhead near 1.4x instead of the 3x of replication, but it makes repair expensive. In a production-style trace, repairing a lost block under Reed-Solomon RS(10,4) moves 10x the lost data across the network, and every degraded read pays the same fan-in. Existing remedies each give up something. Locally repairable codes cut repair reads but spend extra storage, and bandwidth-optimal regenerating codes `[TODO: cite the specific cost, e.g., sub-packetization, helper count, or disk I/O amplification]` and hurt degraded reads. We present ECStore, an erasure-coded storage system built on `[TODO: one-sentence key insight / the new code]`. This lets ECStore repair failures with far less network traffic without paying for it in storage or in degraded-read latency. ECStore `[TODO: one clause on the main system mechanisms, e.g., tier-aware placement across HDD and NVMe]`. On a 20-node cluster with 25 GbE networking and HDD and NVMe tiers, ECStore reduces repair bandwidth by 62% relative to RS(10,4) while using 1.18x storage overhead instead of 1.4x, and its degraded-read p99 latency stays within 8% of RS.

(About 150 words. Add one sentence of the form "ECStore also outperforms LRC/Clay by X" once those baselines exist.)

---

## Part 3. Rewritten Introduction

### 1  Introduction

Cloud storage systems hold exabytes of data on commodity servers whose disks, nodes and racks fail continuously. To survive failures without tripling the cost of storage, providers replace three-way replication with erasure codes. A Reed-Solomon code such as RS(10,4) stores 10 data blocks plus 4 parity blocks, tolerates any 4 losses, and costs 1.4x in raw capacity instead of 3x.

The savings come with a recurring operational cost: **repair**. To rebuild one lost block, an RS code must read 10 surviving blocks and ship them to one node, so the network and disks move 10x the lost data. In our trace, this is exactly what we observe: repair traffic of RS(10,4) is 10x the data lost `[TODO: trace source, size, duration, and share of cluster traffic consumed by repair]`. Repair competes with foreground traffic, and the same 10-block fan-in is paid by every degraded read, where a client reads a block whose home node is down or slow. Repair traffic therefore both stretches the window of vulnerability to further failures and inflates tail latency for users.

The literature has attacked this problem from several directions, but each answer gives up something that production operators care about:

- **Replication** has cheap repair (1x) but costs 3x in storage. At cluster scale this is the cost that erasure coding was adopted to avoid.
- **Locally repairable codes (LRC)** cut repair fan-in by adding local parities, but the extra parities raise storage overhead `[TODO: quote concrete numbers for the LRC configuration you compare against, e.g., its overhead and repair reads]`.
- **Regenerating codes (e.g., MSR/Clay)** reach the theoretical minimum of repair bandwidth, but `[TODO: state the cost you actually measured, e.g., many helper nodes contacted, sub-packetization causing small disk reads, and degraded-read behavior]`.
- **Plain RS** has the best storage and simple reads, but pays the full 10x repair fan-in.

No existing point gives low storage overhead, low repair traffic and RS-like degraded-read latency at the same time. `[TODO: confirm with your related-work survey that this is true for your baselines. This is the paper's central claim.]`

**Key insight.** `[TODO: Replace with the real one. It should be one or two sentences that explain why the three-way tradeoff can be broken. For example: "Our key observation is that X about failure patterns / the structure of the code allows Y." State why previous designs missed it.]`

Building a system around this insight raises three challenges. `[TODO: rewrite with your real challenges. Candidates, each with the idea that solves it:`
1. *`Code construction: the code must reach a given overhead (1.18x) while keeping repair fan-in low. → [how your code does it].`*
2. *`Degraded reads: repair-efficient codes tend to read from more nodes or in smaller pieces, which hurts the tail. → [mechanism].`*
3. *`Heterogeneous tiers and placement: HDD and NVMe tiers differ by orders of magnitude in random-read cost, so a code that reads small sub-blocks may be fast on NVMe and slow on HDD. → [tier-aware layout/placement].`*`]`

**ECStore.** We present ECStore, an erasure-coded storage system that `[TODO: one-sentence summary of the design]`. We implemented ECStore in 11k lines of Go and evaluated it on a 20-node cluster with 25 GbE networking and both HDD and NVMe tiers, against RS(10,4) `[TODO: and LRC / Clay baselines]`. Our evaluation shows:

- **Repair.** ECStore reduces repair bandwidth by 62% relative to RS(10,4), from 10x the lost data to about 3.8x `[TODO: confirm same-trace measurement]`.
- **Storage.** ECStore uses 1.18x storage overhead versus 1.4x for RS(10,4), 16% less capacity.
- **Foreground latency.** Degraded-read p99 latency stays within 8% of RS(10,4).
- **Limits.** `[TODO: state honestly where ECStore loses, e.g., write/update cost, multi-failure behavior, or CPU overhead, with the numbers.]`

**Contributions.** This paper makes the following contributions:

1. A quantified characterization of repair cost in erasure-coded clusters, including the 10x repair amplification of RS(10,4) in our trace `[TODO: and what it implies for the existing remedies]`.
2. `[TODO: The code / the key insight, in one line.]`
3. The design and implementation of ECStore, which `[TODO: system mechanisms for challenges 2 and 3]`.
4. An evaluation showing 62% lower repair bandwidth, 1.18x storage overhead, and degraded-read p99 within 8% of RS.

*(No section-by-section roadmap. Only add one if the venue or page budget needs it.)*

---

## Part 4. Rewritten Background + Motivation

### 2  Background and Motivation

#### 2.1  Erasure coding in storage clusters

A (k, m) erasure code splits an object into k data blocks and computes m parity blocks. Any k of the k+m blocks reconstruct the object. The blocks are placed on distinct failure domains (nodes or racks), so the system tolerates up to m failures. Storage overhead is (k+m)/k. For RS(10,4) this is 1.4x, versus 3x for three-way replication, and it tolerates 4 losses where replication with 3 copies tolerates 2.

Two operations matter for the rest of the paper.

- **Repair.** When a node or disk fails, the system reconstructs every block that lived on it and writes it to a replacement. For RS(k, m), reconstructing one block needs k surviving blocks. Repair traffic is therefore k times the lost data, i.e., **10x for RS(10,4)**.
- **Degraded read.** When a client requests a block whose node is unavailable or slow, the system reconstructs it on the fly from k other blocks. This is on the critical path of foreground reads, so it determines tail latency under failure.

#### 2.2  Why repair is a problem

Repair is not rare. At cluster scale, some disk or node is always failing or being drained `[TODO: failure rate from your trace or a cited study, e.g., failures per day per 1,000 nodes, and the fraction of cluster traffic consumed by repair]`. In our trace, RS(10,4) repair moves 10x the lost data `[TODO: absolute volume per day, share of network or disk bandwidth]`. This has three consequences:

1. **Network and disk load.** Repair traffic competes with foreground I/O and slows it down.
2. **Longer vulnerability windows.** Slower repair keeps stripes at reduced redundancy for longer, increasing the chance of data loss from additional failures.
3. **Degraded-read tail latency.** A degraded read touches k blocks on k nodes, and tail latency is set by the slowest.

Figure 1 `[TODO]` should show the repair traffic of RS(10,4) over time in the trace, normalized to the lost data, with the 10x line marked.

#### 2.3  The design space and why existing points fall short

We compare the existing approaches on the three axes that matter to operators: storage overhead, repair traffic, and degraded-read latency.

| Approach | Storage overhead | Repair traffic | Degraded-read latency | Main drawback |
|---|---|---|---|---|
| 3-way replication | 3x | 1x | Lowest | Capacity cost |
| RS(10,4) | 1.4x | 10x | Fan-in of 10 blocks | Repair amplification |
| LRC `[TODO: config]` | `[TODO]` | `[TODO]` | `[TODO]` | Extra parities raise overhead |
| Regenerating (MSR/Clay) `[TODO: config]` | ≈1.4x | Near the theoretical minimum | `[TODO]` | `[TODO: sub-packetization, helper fan-in, small reads on HDD]` |
| **ECStore** | **1.18x** | **−62% vs RS (≈3.8x)** | **p99 within 8% of RS** | `[TODO: stated limitation]` |

*(The first four rows must be filled with values you measured or can cite. The ECStore row is from your results.)*

Two observations from this table motivate ECStore.

**Observation 1: Repair efficiency has so far been bought with storage or with read latency.** LRC pays in capacity. Regenerating codes pay in complexity and in read patterns that are expensive on slow media. Our numbers show a gap: nothing achieves less than RS(10,4)'s storage and less than its repair traffic while keeping degraded reads close to RS.

**Observation 2: Heterogeneous tiers make the read pattern as important as the byte count.** On NVMe, reading many small sub-blocks is cheap, but on HDD, it is dominated by seeks. A code that minimizes bytes moved can still lose on HDD. A design aimed at real clusters must take the tier into account. `[TODO: back this with a microbenchmark of your own: HDD vs NVMe cost of the access pattern in question.]`

#### 2.4  Goals and non-goals

ECStore targets clusters of the kind we measured: `[TODO: scale, failure model, object sizes]`, with HDD and NVMe tiers, 25 GbE networking and independent node and disk failures. Its goals are:

- **G1.** Storage overhead below that of RS(10,4).
- **G2.** Repair traffic substantially below 10x the lost data.
- **G3.** Degraded-read tail latency comparable to RS.

Non-goals: `[TODO: e.g., geo-distributed repair, correlated rack-scale failures, in-place small updates. State what you do not handle, so reviewers don't assume you claim it.]`

---

## Part 5. Notes for the next revision

1. **Insight first.** Everything in brackets depends on one sentence: why can your code beat the existing tradeoff? Write that sentence before anything else. If you can't write it crisply, the paper is not ready.
2. **Add the missing baselines.** LRC and a regenerating code (Clay) are unavoidable comparisons.
3. **Scale.** Run or simulate beyond 20 nodes, or avoid any scalability claim.
4. **Report where you lose.** The 8% degraded-read gap and any write, update or CPU cost should be stated in the intro. PCs trust papers that say this up front.
5. **Evaluation plan** (to match the intro claims): (a) repair bandwidth and repair time versus baselines on the trace, (b) storage overhead, (c) degraded-read latency, p50 and p99, under foreground load, (d) HDD versus NVMe behavior, (e) multi-failure and slow-node behavior, (f) CPU and write/update overhead, (g) ablation of each mechanism.
