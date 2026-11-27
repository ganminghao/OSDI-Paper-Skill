# ECStore: diagnosis and OSDI rewrite

**Classification.** Mode B (rough draft → OSDI rewrite). Track `storage_db` (with a `distributed_net_cloud` flavor). Archetype: new mechanism (a new erasure code plus the storage system around it).

**Assumptions (change me if wrong).**
- "Reduces repair bandwidth by 62%" is measured against RS(10,4) on your trace.
- The two ECStore storage numbers are comparable at equal fault tolerance. The draft does not say this, so I flag it below.
- I do not know how the new code works. Everything about its construction is a `[TODO-FACT]`. I did not invent a mechanism, a name for the idea, or any numbers beyond your facts.

---

## 1. Diagnosis: why this draft would not pass an OSDI PC

I ran the skill's linter. It flagged four intensifiers ("novel", "highly", "significantly", "very"), one unquantified comparative, no limitations language, and diary-style narration ("we first tried…"). Ranked by how much each hurts the paper:

| # | Defect | Why a PC member reacts badly | Fix applied |
|---|---|---|---|
| 1 | **Opens with importance, not a mismatch.** "Distributed storage is very important" says nothing a reviewer doesn't know. | The reader has no idea why this paper exists. | Open with the measured tension. RS(10,4) costs 1.4x storage, and rebuilding one lost block moves 10x the lost data. |
| 2 | **No measured wall.** Your best fact (10x repair traffic in your trace) is missing from the draft. | A claim like "repair was slow" cannot be checked. A number on page 1 turns it into a fact. | The 10x figure is the hook in the abstract, in §1 and in §2. |
| 3 | **Strawmen told as a diary.** "We first tried replication… then Reed-Solomon… so we designed a new code." | It reads as a lab notebook. The PC wants each alternative rejected by a mechanism, not by chronology. | Replication and RS are each rejected by a cost mechanism (§2.2). |
| 4 | **No insight.** "We designed a new code" is an artifact, not an idea. | The PC cannot name or remember the idea and will ask "why is this not LRC, Clay or Piggybacking?" | Insight slot added with `[TODO-FACT]`. This is the biggest open item (see §5). |
| 5 | **Adjectives instead of numbers.** "Highly scalable", "significantly faster". | These invite "compared to what?" and are the most common reason for a hostile review. | Replaced with your numbers. |
| 6 | **Claims your evidence does not support.** "Highly scalable" rests on 20 nodes. "Significantly faster" is unsupported, because your degraded-read p99 is *within 8% of RS*, which is parity, not a speedup. | A detractor will cite these as overclaiming and distrust everything else. | I removed both claims. The abstract claims repair bandwidth and storage. I list the experiment that would earn a scalability claim. |
| 7 | **No baselines.** Only RS and replication are mentioned. | The usual comparison set (locally repairable codes, regenerating or repair-optimized codes) is missing. Reviewers will ask for it. | Evaluation plan includes these as `[TODO-EXP]`. I do not cite specific papers I have not verified. |
| 8 | **Roadmap sentence instead of content.** "Section 2 is background…" | It carries no information, and the abstract has no space to waste. | Removed from the abstract. The intro ends with contributions and an optional one-line roadmap. |
| 9 | **Setup stated as an afterthought.** "Tested on 20 machines." | The mixed HDD/NVMe tiers and 25 GbE are the interesting conditions. | Moved to the abstract and §1 with the real configuration. |
| 10 | **No scope, failure model or limitations.** | Maturity signal missing. A hidden limit becomes reviewer ammunition. | Scope and limitations are called out, with TODOs for the unknown ones. |

**Biggest technical question a reviewer will ask.** ECStore has *lower* storage overhead (1.18x) and *lower* repair traffic than RS(10,4) (1.4x), at equal degraded-read p99. Most repair-efficient codes pay with extra storage. A reviewer will immediately ask:
1. Does ECStore tolerate the same number and pattern of failures as RS(10,4)?
2. What does it give up? Write cost, encode CPU, small-write amplification, and the failure patterns it cannot recover are all candidates.

The draft must answer this, and I have placed explicit slots for it.

---

## 2. Reasoning scaffold

**Mismatch.** Erasure coding is deployed to avoid replication's storage cost. Rebuilding one lost block of RS(k=10, r=4) requires reading k=10 blocks. In your trace this makes repair traffic 10x the lost data, which is exactly the mechanism of the wall.

**Tension.** Today you pick one:
- **Replication** has cheap repair but a high storage cost (3x is typical, `[TODO-FACT: replication factor you compare against]`).
- **RS(10,4)** has 1.4x storage but 10x repair traffic.
- ECStore gets 1.18x storage with 62% less repair bandwidth than RS (≈3.8x lost data if measured against the 10x figure; `[TODO-FACT: confirm]`).

**Hook.** Your trace: RS(10,4) repair traffic is 10x the lost data. `[TODO-FACT: trace source, duration, number of nodes/disks, failure types, the share of repair that is single-block]`.

**Strawmen (rejected by mechanism).**
1. *Replication.* Cost scales with the copy count. `[TODO-FACT: its overhead in your comparison]` versus 1.18x.
2. *Plain RS(10,4).* Repair reads k blocks to rebuild one, so repair traffic scales with k. Raising k lowers storage but raises repair traffic further.
3. *Optional third strawman, if you have it:* existing repair-optimized codes. `[TODO-FACT: which ones you compared, and the mechanism by which each falls short, e.g. extra storage, extra I/O, or restricted parameters]`.

**Insight.** `[TODO-FACT: one sentence, in the form "Observation → consequence for the code", and a name for it.]` Do not write "we designed a new code". Say what property of the failures or of the code makes repair cheap without costing storage. Any observation about the trace (for example, what fraction of repairs are single-block failures) is a *hypothesis* until you measure it.

**Challenge → mechanism map (to fill in).**

| Challenge | Mechanism | Section |
|---|---|---|
| C1: A code that cuts repair reads without raising storage | `[TODO-FACT: code construction]` | §4.1 |
| C2: Keep degraded-read tail latency near RS | `[TODO-FACT]` | §4.2 |
| C3: Fit HDD and NVMe tiers (placement, repair scheduling) | `[TODO-FACT]` | §4.3 |

**Evaluation matrix.**

| RQ | Claim | Baseline | Metric | Status / what a negative result means |
|---|---|---|---|---|
| RQ1 | ECStore cuts repair bandwidth by 62% | RS(10,4) in your system and state-of-practice | repair bytes per lost byte, repair time | Measured (62%). `[TODO-EXP: repair time, not just bandwidth]` |
| RQ2 | Storage overhead 1.18x vs 1.4x | RS(10,4), replication | bytes stored / bytes of user data | Measured. `[TODO-FACT: same fault tolerance?]` |
| RQ3 | Degraded-read p99 within 8% of RS | RS(10,4) | p99 latency of degraded reads | Measured. `[TODO-EXP: load levels, object sizes, HDD vs NVMe]` |
| RQ4 | Each mechanism matters | ECStore minus each mechanism | repair bw, p99 | `[TODO-EXP]` ablation per insight |
| RQ5 | What it costs | RS | encode/decode CPU, write throughput, small-write amplification | `[TODO-EXP]` |
| RQ6 | Failure behavior | RS | multi-failure recovery, correlated failures | `[TODO-EXP]` |
| RQ7 | Scales (only if you keep that claim) | RS | repair/degraded read as nodes grow | `[TODO-EXP]` 20 nodes cannot show this. Either run larger-scale emulation or simulation, or do not claim scalability. |
| RQ8 | Where it loses | RS | `[TODO-EXP]` | At least one regime (e.g. small objects, write-heavy, or specific failure patterns). |

---

## 3. Rewrite

### Title options
1. **ECStore: Repair-Efficient Erasure Coding at Low Storage Overhead**
2. **ECStore: Cutting Repair Bandwidth in Erasure-Coded Storage Without Costing Space**
3. **ECStore: Cheap Repair for Erasure-Coded Cloud Storage**

### Abstract (about 190 words)

Erasure coding keeps cloud storage costs low, but it makes repair expensive. In our production-style trace, repairing a Reed-Solomon RS(10,4) stripe moves 10x the lost data, because each lost block is rebuilt from ten surviving blocks. Existing alternatives are not a fix: replication removes the repair cost but multiplies storage, and plain RS pays 1.4x storage for the 10x repair traffic. `[TODO-FACT: one clause on why existing repair-optimized codes still fall short.]` The key insight of ECStore is `[TODO-FACT: named insight in one sentence]`. ECStore is an erasure-coded storage system built on a new code, `[TODO-FACT: one sentence on how the code works and what it requires]`, with `[TODO-FACT: placement and degraded-read mechanism]` to keep degraded reads fast. We implement ECStore in 11k lines of Go and evaluate it on a 20-node cluster with 25 GbE and both HDD and NVMe tiers. Compared with RS(10,4), ECStore cuts repair bandwidth by 62% with 1.18x storage overhead (versus 1.4x) and keeps degraded-read p99 latency within 8% of RS. `[TODO-EXP: add a sentence on the cost, e.g. encode CPU or write throughput, and on any regime where RS wins.]`

*Notes.* I deleted "novel", "highly scalable" and "significantly faster". If you later run larger-scale experiments, add one scale number back. The phrase "production-style trace" must become the true description of your trace, so replace it once you know (`[TODO-FACT]`).

### 1 Introduction (about 1,150 words; bracketed items are yours to fill)

**P1: Stakes and trend.**
Cloud storage systems keep exabytes of data on commodity servers, and they cannot afford to keep three copies of everything. Operators therefore move cold and warm data to erasure codes: Reed-Solomon codes such as RS(10,4) store 1.4x the user data and survive any four failures per stripe, compared with 3x for triple replication. `[TODO-FACT: 2–4 citations for deployments of RS in production, only ones you have verified]`. Machine, disk and rack failures are routine at this scale, so these systems rebuild lost blocks continuously, and repair is part of normal operation, not an exception. Repair therefore consumes network and disk bandwidth that serving requests also need.

**P2: The wall.**
RS repair is expensive because of how the code works: rebuilding one lost block requires reading k surviving blocks from k different nodes. For RS(10,4) that is ten blocks read and transferred to recover one. In our trace `[TODO-FACT: trace source and length]`, repair traffic of RS(10,4) is 10x the lost data (Figure 1). Wider stripes, which lower storage overhead, make this worse, since repair traffic grows with k. Operators are stuck with a trade-off: pay for storage (replication, or narrow stripes) or pay for repair bandwidth (wide RS stripes). `[TODO-FACT: how much of cluster bandwidth or repair time this corresponds to in your trace, if you can report it]`.

**P3: Why the obvious fixes fail.**
Three obvious responses each give up something. *Replication* eliminates the decoding cost, since repair is a copy, but it multiplies storage by the number of copies `[TODO-FACT: factor]`, which is the cost erasure coding was adopted to avoid. *Plain RS with a smaller k* shrinks repair traffic in proportion to k, but at a higher storage overhead, since the parity share grows. *Existing repair-optimized codes* `[TODO-FACT: name the specific families you evaluated or considered, and state the mechanism by which each falls short, for example added storage overhead, restrictive parameters, or degraded-read cost]` are the closest prior work, and we compare against them in §6. In short, no design today gives low storage overhead, low repair traffic and RS-like degraded-read latency at the same time.

**P4: Key insight.**
Our key insight is `[TODO-FACT: insight, one sentence, named]`. `[TODO-FACT: how you validated it, e.g. a measurement on the trace, or a short argument]`. This observation lets ECStore `[TODO-FACT: consequence for the code]`. Without it, a code could cut repair reads, but only by adding parity, which raises storage overhead above RS's.

**P5: System overview and challenges.**
ECStore is an erasure-coded storage system built around this insight. Building it raises three challenges. First, the code must reduce the number of blocks read during repair without raising storage overhead above that of RS(10,4) (§4.1). `[TODO-FACT: mechanism]`. Second, a cheaper repair must not cost reads when a node is down. Degraded reads are on the critical path of user requests, so they must stay close to RS in tail latency (§4.2). `[TODO-FACT: mechanism]`. Third, the system runs on both HDD and NVMe tiers, whose bottlenecks differ, so ECStore must `[TODO-FACT: placement and repair scheduling]` (§4.3). We state the failure model (§3): `[TODO-FACT: how many and which failures ECStore tolerates, compared with RS(10,4)]`.

**P6: Results.**
We implement ECStore in 11k lines of Go and evaluate it on a 20-node cluster with 25 GbE networking and HDD and NVMe tiers. Against RS(10,4), ECStore reduces repair bandwidth by 62% (§6.2). It stores data at 1.18x overhead rather than 1.4x (§6.2), and keeps degraded-read p99 latency within 8% of RS (§6.3). `[TODO-EXP: write the cost numbers, e.g. encode/decode CPU, write throughput or small-write amplification, and the regime in which RS(10,4) is better (§6.5).]` We have not evaluated ECStore beyond 20 nodes, so we make no claim about larger clusters `[or: TODO-EXP scale experiment]`.

**Contributions.**
- **Analysis.** A trace-driven analysis showing that RS(10,4) repair traffic is 10x the lost data, and why replication, narrower RS and `[TODO-FACT: prior codes]` do not close the gap (§2).
- **Idea and design.** `[TODO-FACT: the named insight]`, and the code and mechanisms it yields, which together keep degraded-read tail latency close to RS (§3, §4).
- **System.** ECStore, an 11k-line Go implementation supporting HDD and NVMe tiers `[TODO-FACT: open-source or artifact status]`.
- **Evidence.** An evaluation on a 20-node cluster showing a 62% reduction in repair bandwidth at 1.18x storage overhead (versus 1.4x for RS(10,4)), with degraded-read p99 within 8% of RS (§6).

*(Optional last line, only if space permits: "§2 shows the measurements, §3–§4 the design, §6 the evaluation.")*

### 2 Background and Motivation

#### 2.1 Background: erasure-coded storage and repair

An RS(k, r) code splits an object into k data blocks and adds r parity blocks. Any k of the k+r blocks reconstruct the data, so the stripe tolerates r failures and stores (k+r)/k times the user data: RS(10,4) has overhead 1.4x. Triple replication stores 3x the data and tolerates two failures. `[TODO-FACT: the replication factor used as the baseline]`

Two operations matter for this paper.
- **Repair.** When a block is lost, the system reconstructs it on a healthy node. In RS this reads k surviving blocks.
- **Degraded read.** When a client reads a block on a failed or unavailable node, the system reconstructs it on the fly, so the read is as slow as the reconstruction.

Repair traffic is the bandwidth that repair consumes, and we measure it as bytes transferred per byte lost. Degraded-read tail latency is the p99 latency of reads that need reconstruction.

#### 2.2 Motivation: repair dominates the cost of erasure coding

**Setup.** We analyze `[TODO-FACT: trace description: source, duration, cluster size, number of failure events, number of blocks repaired]`. We replay the same failures under replication and RS(10,4).

**Observation 1: RS repair moves 10x the lost data.**
Figure 1 shows that RS(10,4) repair traffic is 10x the lost data in our trace. This is not trace noise. Each rebuild reads k=10 blocks to recover one, so repair traffic scales with k. `[TODO-EXP: Figure 1, bars for replication, RS(10,4) and ECStore, y-axis = bytes moved per byte lost. Also report how much of the cluster's network or disk time repair uses in the trace.]`

**Observation 2: the two standard designs trade space against repair.**
Table 1 puts the options side by side.

| Design | Storage overhead | Repair traffic (bytes per lost byte) | Failures tolerated |
|---|---|---|---|
| Replication | `[TODO-FACT]` | `[TODO-FACT: ~1x]` | `[TODO-FACT]` |
| RS(10,4) | 1.4x | 10x (measured) | 4 |
| `[TODO-FACT: closest repair-optimized code(s)]` | `[TODO-FACT]` | `[TODO-FACT]` | `[TODO-FACT]` |
| **ECStore** | **1.18x** | **≈3.8x** (62% below RS; `[TODO-FACT: confirm]`) | `[TODO-FACT]` |

Replication reduces repair traffic but pays in space. Plain RS reduces space but pays in repair traffic, and a wider stripe lowers storage further and raises repair traffic further. `[TODO-EXP: a sweep over k in the trace would make this observation quantitative.]`

**Observation 3: repair must not worsen degraded reads.**
Degraded reads sit on the client's critical path. A code that cuts repair reads by moving work elsewhere can lengthen the p99 of degraded reads. `[TODO-EXP: show degraded-read p99 for RS(10,4) on HDD and NVMe, so the reader sees the baseline that ECStore must stay within 8% of.]` The target is therefore parity with RS(10,4) on degraded-read p99, not a speedup.

**Observation 4: HDD and NVMe tiers behave differently.**
`[TODO-FACT/TODO-EXP: one measurement showing how repair or degraded-read cost differs on HDD versus NVMe (for example, seek-bound versus network-bound repair). If there is none, drop the tier-specific challenge from §1 P5.]`

#### 2.3 Challenges and summary

The observations translate into three challenges, each answered in §4:

| Challenge | Derived from | Answered in |
|---|---|---|
| C1: cut repair reads below k without adding storage overhead | Obs. 1, 2 | §4.1 |
| C2: keep degraded-read p99 within RS's | Obs. 3 | §4.2 |
| C3: handle HDD and NVMe tiers in placement and repair | Obs. 4 | §4.3 |

Replication and plain RS are each on one end of the trade-off. ECStore's goal is to get 1.18x storage overhead and low repair traffic together. §3 gives the overview and §4 the design.

---

## 4. Change log (what changed and why)

| Change | Reason (from the skill's corpus-backed conventions) |
|---|---|
| Removed "very important…" opener and led with the measured 10x repair cost | OSDI abstracts open with a mismatch plus a number, not with importance. About 80% of abstracts contain a number. |
| Rewrote the abstract in five moves (stakes, wall, insight, system, results) with 150–230 words | Matches the corpus median of about 188 words. |
| Turned "we first tried replication… then RS… so we designed a code" into mechanism-based strawmen | PC members read chronology as a diary. Mechanism-based rejection closes the "have you read X" objection. |
| Deleted "novel", "highly scalable", "significantly faster" | Intensifiers appear in about 1 per 1,000 words in the body. Unquantified comparatives get flagged by reviewers. |
| Dropped scalability and speedup claims | 20 nodes and "within 8% of RS" do not support them. The rewrite claims only what you measured. |
| Added an insight slot and an explicit challenge → section map | The PC discusses papers by their named ideas. Design should be organized by challenge. |
| Moved the setup (20 nodes, 25 GbE, HDD/NVMe, 11k lines of Go) into the abstract and §1 P6 | Reviewers want implementation and testbed conditions up front. |
| Replaced the roadmap with contribution bullets that point to sections | Intros end with 3–4 testable contributions, each tied to evidence. |
| Built §2 around your own trace, with numbered observations | Motivation should be a measurement, not a background survey. |

---

## 5. Open questions and TODOs, ranked by reviewer-rejection risk

1. **The insight and the code (highest risk).** What is the code, why does it cut repair reads, and what is the one-sentence named insight? Without this the paper reads as "we built another code" and the PC will ask why it is not an existing repair-optimized code.
2. **Fault-tolerance parity.** Does 1.18x storage tolerate the same failures as RS(10,4)? If not, the 1.18x versus 1.4x comparison is unfair. State it, or compare against RS configured at equal tolerance.
3. **Baselines.** Add the strongest repair-efficient codes as baselines, plus replication, in a real system, not only analysis. `[TODO-EXP]`
4. **The trace.** Source, size, duration, failure types. Is it production or synthetic? If synthetic, say so and do not call it production.
5. **Costs and losing regimes.** Encode/decode CPU, write throughput, small-write amplification, multi-failure and correlated-failure behavior, and at least one workload where RS wins. `[TODO-EXP]`
6. **Scale.** 20 nodes is small. Either add a larger-scale simulation or emulation, or state "we evaluate at 20 nodes" as a limitation and drop any scalability claim.
7. **Repair time versus repair bandwidth.** A 62% bandwidth cut does not necessarily mean 62% faster repair. Report repair time and foreground-interference effects.
8. **Variance.** Report at least 5 runs with standard deviation for the headline numbers.
9. **Name and title.** Confirm "ECStore" is not a name in use. Pick a title from the three options.
10. **Page limits and anonymity.** Check the current OSDI call for papers before finalizing.

**Numbers I derived and you must confirm:** ≈3.8x repair traffic for ECStore (0.38 × 10x), which assumes the 62% is relative to RS(10,4) on the same trace.
