# Paragraph flow and sentence-to-sentence cohesion

Table of contents
1. What the corpus shows about how OSDI sentences connect
2. Four cohesion laws between adjacent sentences
3. Six paragraph templates (sentence by sentence)
4. Anatomy of real moves in three Best-Paper-quality paragraphs
5. Transition lexicon, banned crutches, and a 60-second repair checklist

Use this file when drafting or rewriting any paragraph, and whenever a paragraph "reads choppy" even though each sentence is correct. `writing-style-and-prose.md` says what a paragraph must do (claim → evidence → hand-off); this file says how the sentences inside it hold together.

## 1. What the corpus shows about how OSDI sentences connect

Measured over 64 OSDI '22–'26 full texts (about 736,000 words, about 29,600 body sentences; references removed; regex counts on pdftotext output, so treat as approximate):

| Cohesion device | Per paper | Per 100 sentences | Reading |
|---|---|---|---|
| Sentence starts with **This / These / Such** (This approach, This design, This process, This observation, This allows, This means...) | ~30 | ~6.4 | The dominant way to chain: the next sentence reaches back and names what the previous one ended with |
| Sentence starts with **To + verb** (To address, avoid, achieve, ensure, reduce, enable, mitigate, prevent, handle, minimize) | ~14 | ~3.1 | Purpose-fronting: state the need, then the mechanism in the main clause |
| **However,** | ~10 | ~2.2 | The main contrast pivot; other contrasts are rarer (In contrast ~2, Instead ~1, Unfortunately ~1) |
| **First, Second, Third, Finally,** | ~10 | ~2.2 | Enumeration inside a paragraph, usually for 2–4 parallel mechanisms |
| **Therefore / Thus / As a result / Consequently,** | ~8 | ~1.7 | Explicit consequence |
| **For example, / Specifically,** | ~7 / ~3 | ~1.5 / ~0.6 | Zoom-in to an instance |
| **Moreover, / Furthermore,** | ~2 / ~1.6 | ~0.45 / ~0.35 | Rare: about 8 times less frequent than This/These/Such chaining (combined) |
| **In addition, / Additionally,** | ~1 / ~1.1 | ~0.2 / ~0.25 | Rare |
| **Besides, / It is worth noting / What's more** | under 0.2 | under 0.05 | Almost absent |
| **First and foremost / Needless to say** | 0 | 0 | Absent from all 64 papers |

Interpretation: OSDI prose links sentences by **content** (a noun phrase or purpose carried forward) far more than by **additive glue** (Moreover, Furthermore). Each sentence's last words become the next sentence's subject or purpose. Contrast, consequence and enumeration markers are used where a real logical relation exists. This is also why the first-sentence skim works: every sentence is already tied to its neighbour by meaning.

Caveat: counts come from regexes on extracted PDF text and cover only the sentence-initial forms listed. They show the relative weight of devices, not a quota to hit.

## 2. Four cohesion laws between adjacent sentences

### Law 1: Given → New relay
Put the **new** idea at the end of sentence k. Open sentence k+1 by pointing back at it with a short anaphor (This mismatch..., Those layers..., Under such contention..., To eliminate this stall...), then add the next new idea at the end. A paragraph is a chain A → B, B → C, C → D.
- Weak: "Prefill is compute-bound. The decode phase is memory-bound. GPU utilization is a problem. Batching is used by systems."
- Strong: "Prefill is compute-bound, whereas decoding is memory-bound. **This asymmetry** means that batching them together lets each phase slow the other down. **To avoid this interference**, systems either ...".
Why: the reader never has to guess how sentence k+1 relates to sentence k, and the argument cannot skip a step without leaving a visible gap.
Name the carried-forward thing with a **summary noun** when the previous sentence was long: This approach, This design, This observation, This mismatch, This process, This policy, These constraints. Avoid bare "This" followed by a verb when two candidate referents exist ("This allows..." is common in the corpus, but only when the referent is unambiguous).

### Law 2: Constant subject for steps of one mechanism
When describing what a component does, keep one grammatical subject across consecutive sentences instead of rotating nouns.
- Weak: "A request arrives at the router. The cache is then checked by the scheduler. Load latency is estimated. A node is selected."
- Strong: "When a request arrives, the scheduler checks every cache tier, estimates the load latency of each hit, and selects the node that meets the SLO at the lowest cost. If no node qualifies, the scheduler queues the request and ...".
Switch subject only to mark a change of actor (system → hardware, system → baseline).

### Law 3: Umbrella claim, then colon or semicolon unpacking
State the unifying point first; then list parallel concrete items after a colon, separated by semicolons or First/Second.
- "Existing designs fail for two reasons: static partitioning cannot follow load shifts; and per-request scheduling ignores cache state."
- "XRP addresses this with two ideas. First, ... Second, ...". (enumeration with First/Second/Finally is about 10 per paper)
Keep items grammatically parallel (all clauses, or all noun phrases).

### Law 4: Use the logical connector that names the real relation
Replace additive glue with the operator that matches the content.

| Relation | Use | Example opening |
|---|---|---|
| Contrast with an expectation | However, / Whereas / In contrast, / Instead, / Unfortunately, | "However, this assumption no longer holds once ..." |
| Cause or consequence | As a result, / Consequently, / Hence, / Thus, | "Consequently, the driver needs only a small digest of file-system state." |
| Purpose | To + verb, subject + verb | "To avoid stalling prefill, the scheduler overlaps loads with ..." |
| Instance | For example, / Specifically, | "For example, a 128K-token context needs ..." |
| Concession | Although X, Y / Despite X, Y / Even with X, Y | "Even with batching, the per-request fixed cost remains." |
| Sequence of mechanisms | First, / Second, / Third, / Finally, | one per parallel item |
| Reformulation | In other words, / That is, | only when the first phrasing is abstract |
If no real relation exists between two sentences, they probably belong in different paragraphs, or the paragraph has no single claim.

## 3. Six paragraph templates (sentence by sentence)

Each template gives the job of every sentence, a typical opening hook, and a skeleton with placeholders. Lengths: 4–7 sentences, 100–180 words. Replace brackets with your facts; never fill a bracket with an invented number (use `[TODO-EXP: ...]`).

### Template 1: Wall paragraph (introduction P2; motivation)
- S1 **Legacy design and why it was right**: "[Legacy design] assumes [assumption], which held when [old regime]."
- S2 **What changed**: "However, [new workload or hardware] now [change, with number]."
- S3 **Mechanistic breakdown** (anaphora on S2): "This shift breaks [assumption] because [mechanism]."
- S4 **Quantified consequence**: "On [setup], [metric] degrades by [N]× (Figure 1), with [Y]% of [resource] spent on [waste]."
- S5 **Named problem / hand-off**: "We call this [Problem name]; it limits [goal] regardless of [obvious knob]."
Check: S3 starts with This + summary noun; S4 contains a number and a figure pointer.

### Template 2: Strawman / prior-work rejection (introduction P3; design)
- S1 **Natural fix**: "A natural approach is to [fix]."
- S2 **Partial benefit, stated fairly**: "This works when [condition], and [Prior system] uses it to [benefit]."
- S3 **Mechanistic failure**: "However, in [our setting], [fix] forces [cost] because [mechanism]."
- S4 **Why tuning cannot rescue it**: "Even with [best parameterization], [residual cost] remains (§2.3)."
- S5 **Net gap**: "Thus, existing designs still trade [A] against [B]."
Check: the strawman is killed by a mechanism or a measurement, not by "is not enough".

### Template 3: Key insight and named abstraction (introduction P4; design overview)
- S1 **Core difficulty**: "The key challenge is that [component] lacks [context] that [other layer] holds."
- S2 **Why the context is missing** (anaphora): "Those layers know [what]; [component] sees only [what]."
- S3 **Observation / invariant**: "Our insight is that [workload/hardware regularity], which we validate in §[x]."
- S4 **Scope or freedom the insight buys**: "Hence, [system] focuses on [restricted case] / may reorder [free thing]."
- S5 **Named abstraction and payoff**: "Consequently, [component] needs only [small state], which we term [Name]."
Check: the name appears in S5 and is reused verbatim later.

### Template 4: Mechanism / request lifecycle (design)
- S1 **Trigger and goal**: "When [event], [system] [goal]."
- S2 **Step 1** (same subject): "It first [action on state]."
- S3 **Step 2** (anaphora on state): "Using [that state], it [action]."
- S4 **Completion / output**: "Finally, it [commit / return / update], so that [invariant]."
- S5 **Cost bound**: "Because [reason], this path adds [bound] per [unit] (§6.5)."
Check: one subject, active verbs (decouples, coalesces, enforces, validates), a bound at the end.

### Template 5: Corner case, fast/slow path, failure (design)
- S1 **Violated assumption**: "The fast path assumes [X]; however, [Y] occurs when [condition]."
- S2 **Hazard if unhandled**: "Left unchecked, [this race / crash] would [harm]."
- S3 **Guard** (purpose-fronted): "To prevent this, [system] [detects / fences / versions] [what]."
- S4 **Fallback or recovery**: "On detection, [system] falls back to [slow path] / rolls back [state]."
- S5 **Invariant and frequency**: "This preserves [invariant] and triggers on [Z]% of operations (§6.4)."
Check: the paragraph ends with how rare the slow path is, or why it is cheap.

### Template 6: Evaluation figure reading and attribution (evaluation)
- S1 **Headline + pointer**: "Figure N shows that [system] sustains [X]× the [metric] of [baseline] at [condition]."
- S2 **Trend along the x-axis**: "As [parameter] grows from [a] to [b], the gap widens from [p]× to [q]×."
- S3 **Mechanistic cause**: "This gain comes from [mechanism]; [baseline] instead [stalls / thrashes] on [resource]."
- S4 **Second comparison**: "Against [stronger baseline], the margin narrows to [r]×, since [reason]."
- S5 **Boundary honesty**: "Below [threshold], [system] is [d]% slower because [overhead]."
Check: every sentence carries a number or a reason; the last sentence reports where the system does not win.

Other paragraph jobs (contribution bullets, limitations, related work) follow the same logic; see `section-by-section-blueprint.md` and the rewrites in `writing-style-and-prose.md`.

## 4. Anatomy of real moves (annotated; short phrases quoted only)

The three paragraphs below come from the full texts in the study. Quoted fragments are under 20 words; the rest is paraphrase.

**A. XRP (osdi22-zhong), the insight paragraph.** Sequence of sentences:
1. S1 states the difficulty: "The key challenge in XRP is that the low-level NVMe driver lacks the context that the higher levels provide." (new: *missing context*)
2. S2 picks up *context* by listing what the higher layers hold (block ownership, data interpretation, traversal) — a Given → New relay with a list that makes "context" concrete.
3. S3 gives the observation behind the design: storage-optimized structures live in a small set of large files and change far less often than they are read, and the authors point to a later section where they validate it. (new: *stability*)
4. S4 turns the observation into scope with "Hence, we exclusively focus XRP on operations contained within one file" — a **Hence** that is a real consequence, not glue.
5. S5 begins with "Consequently" and ends by naming the result "which we term the metadata digest". (new: *the named abstraction*)
Moves: difficulty → what is missing → observation → restriction → named payoff. Each sentence ends on the idea the next one uses.

**B. Ensō (osdi23-sadok), the opening paragraph of the introduction.**
1. S1 sets stakes: network performance dictates application performance.
2. S2 gives the trend with numbers (link speeds rising from 100 Mbps to 100 Gbps and beyond) and the counter-trend (CPU scaling slowed), using **While ...** to hold both in one sentence.
3. S3 opens with "Consequently," and describes what NICs and network libraries changed in response (offloads, DPDK, XDP).
4. S4 pivots with "We begin with the observation that despite these changes," and introduces the wall.
Moves: stakes → trend vs. counter-trend (concession in one sentence) → consequence (responses) → "despite these changes" pivot. The pivot works because S3 listed the responses; "these changes" has a concrete referent.

**C. MemLiner (osdi22-wang), the insight sentences.** The paper states its two observations as "First, ... Second, ..." and the second begins "although changing object-access order in application threads would break the application semantics, changing that order in GC would not." Moves: enumeration for parallel insights; **although ... would not** as a concession that carries the asymmetry. Parallel structure (changing X ... changing Y) makes the asymmetry visible at a glance.

Patterns to copy: (1) the relay noun (context, these changes, this asymmetry); (2) a consequence word only where the logic is a consequence; (3) a concessive clause to hold two facts in one sentence; (4) enumeration for parallel mechanisms; (5) the paragraph ends on the thing the next paragraph needs.

## 5. Transition lexicon, banned crutches, and a 60-second repair checklist

### Preferred lexicon
- Backward-pointing: This + {mismatch, asymmetry, observation, design, approach, process, policy, constraint}; These + {costs, constraints, changes}; Such + {contention, stalls}; Under this {load, assumption}; Given this.
- Purpose: To + {avoid, address, ensure, reduce, enable, mitigate, prevent, handle, minimize} ...
- Consequence: Hence, / Consequently, / As a result, / Thus, (use sparingly; once or twice per page).
- Contrast: However, / Whereas / In contrast, / Instead, / Unfortunately, / Although ... / Despite ... / Even with ...
- Zoom: Specifically, / For example, / In particular,
- Enumeration: First, / Second, / Third, / Finally,

### Crutches to cut (rare or absent in the corpus; read as filler or machine-written)
First and foremost; Needless to say; What's more; It is worth noting that; It should be noted that; Besides,; and dense Moreover, / Furthermore, / Additionally, / In addition, (a few per paper is normal; more than about 3 per 1,000 words is a flag). Also cut paragraph openers that only announce a topic: "In this section, we discuss ..."; "Next, we will describe ...".

### 60-second repair checklist for a choppy paragraph
1. Underline the last 3–5 words of each sentence. Does the next sentence start from them (by a summary noun, a pronoun with one referent, or a purpose clause)? If not, reorder or add the anaphor.
2. Does the paragraph have one claim in S1? If two claims, split it.
3. Replace each Moreover / Furthermore / Additionally with the true relation (cause, contrast, purpose, instance) or delete it.
4. Keep one subject through a mechanism description; switch only when the actor changes.
5. Make parallel items parallel (all clauses or all noun phrases) and introduce them with a colon or First/Second.
6. Check S_last: does it give the number, the bound, the boundary, or the hand-off to the next paragraph?
7. Run `scripts/lint_osdi_draft.py` and fix crutch and topic-label warnings.

### Full before/after example (illustrative; placeholders instead of invented facts)
Before (choppy, additive):
"Tiered KV caches are useful for long-context serving. Moreover, they increase capacity. Furthermore, the scheduler needs to be aware of cache loading. It is worth noting that requests may wait for the same context. Additionally, this leads to wasted work."

After (relay, one real logical relation per link):
"Tiered KV caches recover capacity that GPU memory alone cannot hold, but they make a cache hit cost a transfer. **This cost** is invisible to schedulers that treat a hit as free: they place requests on nodes that look idle but are still loading [TODO-EXP: share of requests affected]. **Worse**, requests for the same long context often arrive while the first load is still in flight, and each of them pays for it again. **To avoid this duplicated work**, the scheduler must plan loads against the SLO and treat concurrent requests for one context as a single load."
What changed: each sentence ends on the idea the next one reuses (hit costs a transfer → this cost → duplicated loads → to avoid this duplicated work); additive filler is gone; the last sentence states the design requirement the next paragraph satisfies.
