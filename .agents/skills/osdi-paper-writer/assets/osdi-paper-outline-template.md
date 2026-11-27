# OSDI Paper Blueprint Worksheet

Fill this in top to bottom before drafting prose. If a cell cannot be filled with something specific
(a number, a named mechanism, a baseline), that is the next piece of work to do, not a gap to paper over.

## 0. Meta
- Working title / system name:
- Track (ml_llm_systems | os_kernel_virt_hw | storage_db | distributed_net_cloud | verification_testing_security):
- Paper type (new system | measurement/experience | verification/testing tool | abstraction/interface):
- Evidence available today (prototype? numbers? traces? proofs? production deployment?):

## 1. Tension (one sentence, two competing axes)
"Today you can have ___ or ___, but not both, because ___."

## 2. Empirical hook (what measurement or concrete example proves the wall is real?)
- Setup:
- Number(s):
- Takeaway sentence (a claim, not a description of the plot):

## 3. Strawmen (the 2-3 obvious fixes and why each fails)
| Strawman | Why someone would try it | Why it fails (measured or argued) |
|---|---|---|

## 4. Key insight(s) (named, <= 3)
| Name | One-sentence intuition | What it makes possible that was not before |
|---|---|---|

## 5. Mechanisms: challenge -> mechanism map
| Challenge created by the insight | Mechanism | Section | Corner cases / failure handling |
|---|---|---|---|

## 6. Assumptions, system model, threat/failure model, limitations (state them yourself)

## 7. Abstract (5 moves)
1. Stakes:
2. Wall (problem):
3. Insight:
4. System (what it is/does):
5. Results (numbers vs strongest baseline; deployment):

## 8. Introduction paragraph plan
| Para | Job | Key sentence | Evidence/number |
|---|---|---|---|
| 1 | stakes | | |
| 2 | wall | | |
| 3 | strawmen fail | | |
| 4 | insight | | |
| 5 | system + challenges | | |
| 6 | results + contributions | | |

## 9. Evaluation matrix
| RQ | Claim it supports | Baseline(s) | Workload / trace | Metric | Figure/Table | Would a negative result change the paper? |
|---|---|---|---|---|---|---|
Include: end-to-end, ablation per insight, sensitivity/scale, overhead/cost, failure behavior.

## 10. Reviewer attack list (write the three worst questions and your answer to each)
1.
2.
3.
