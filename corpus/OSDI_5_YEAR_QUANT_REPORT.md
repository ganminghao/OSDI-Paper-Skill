# OSDI 2022-2026 quantitative writing report

Corpus: 346 technical papers (abstract/title level), 56 full texts parsed (of 60 downloaded).

## Abstract & title level (all papers)
### count
```json
346
```

### per_year
```json
{
 "2022": 49,
 "2023": 55,
 "2024": 53,
 "2025": 53,
 "2026": 136
}
```

### per_track
```json
{
 "storage_db": 44,
 "os_kernel_virt_hw": 88,
 "distributed_net_cloud": 62,
 "verification_testing_security": 55,
 "ml_llm_systems": 97
}
```

### track_share_by_year_pct
```json
{
 "2022": {
  "storage_db": 18.4,
  "os_kernel_virt_hw": 24.5,
  "distributed_net_cloud": 16.3,
  "verification_testing_security": 18.4,
  "ml_llm_systems": 22.4
 },
 "2023": {
  "os_kernel_virt_hw": 23.6,
  "verification_testing_security": 20.0,
  "storage_db": 18.2,
  "ml_llm_systems": 16.4,
  "distributed_net_cloud": 21.8
 },
 "2024": {
  "distributed_net_cloud": 20.8,
  "os_kernel_virt_hw": 18.9,
  "ml_llm_systems": 34.0,
  "verification_testing_security": 18.9,
  "storage_db": 7.5
 },
 "2025": {
  "verification_testing_security": 13.2,
  "distributed_net_cloud": 18.9,
  "os_kernel_virt_hw": 24.5,
  "ml_llm_systems": 26.4,
  "storage_db": 17.0
 },
 "2026": {
  "storage_db": 8.8,
  "ml_llm_systems": 33.1,
  "os_kernel_virt_hw": 29.4,
  "distributed_net_cloud": 15.4,
  "verification_testing_security": 13.2
 }
}
```

### title_words
```json
{
 "n": 346,
 "mean": 9.25,
 "p25": 7.0,
 "median": 9.0,
 "p75": 11.0
}
```

### title_colon_pct
```json
76.6
```

### title_colon_pct_by_year
```json
{
 "2022": 73.5,
 "2023": 76.4,
 "2024": 67.9,
 "2025": 69.8,
 "2026": 83.8
}
```

### subtitle_kind_pct
```json
{
 "other (noun phrase etc.)": 53.2,
 "gerund (Doing X ...)": 25.3,
 "article + noun phrase": 20.4,
 "towards": 1.1
}
```

### system_name_one_word_pct
```json
79.6
```

### subtitle_top_words
```json
[
 [
  "for",
  122
 ],
 [
  "and",
  64
 ],
 [
  "with",
  48
 ],
 [
  "a",
  41
 ],
 [
  "systems",
  33
 ],
 [
  "in",
  31
 ],
 [
  "of",
  31
 ],
 [
  "memory",
  31
 ],
 [
  "efficient",
  30
 ],
 [
  "via",
  19
 ],
 [
  "the",
  19
 ],
 [
  "distributed",
  18
 ],
 [
  "an",
  17
 ],
 [
  "learning",
  17
 ],
 [
  "data",
  17
 ],
 [
  "operational",
  17
 ],
 [
  "on",
  16
 ],
 [
  "training",
  15
 ],
 [
  "scheduling",
  14
 ],
 [
  "cloud",
  13
 ],
 [
  "system",
  13
 ],
 [
  "at",
  13
 ],
 [
  "to",
  12
 ],
 [
  "performance",
  11
 ],
 [
  "model",
  11
 ],
 [
  "deep",
  11
 ],
 [
  "inference",
  11
 ],
 [
  "serving",
  11
 ],
 [
  "dynamic",
  11
 ],
 [
  "llm",
  11
 ],
 [
  "large",
  10
 ],
 [
  "applications",
  9
 ],
 [
  "gpu",
  9
 ],
 [
  "scalable",
  9
 ],
 [
  "language",
  9
 ],
 [
  "scale",
  8
 ],
 [
  "enabling",
  8
 ],
 [
  "fast",
  8
 ],
 [
  "cache",
  8
 ],
 [
  "disaggregated",
  8
 ]
]
```

### abstract_words
```json
{
 "n": 346,
 "mean": 185.64,
 "p25": 158.0,
 "median": 188.5,
 "p75": 215.75
}
```

### abstract_sentences
```json
{
 "n": 346,
 "mean": 8.02,
 "p25": 7.0,
 "median": 8.0,
 "p75": 9.0
}
```

### abstract_words_by_year
```json
{
 "2022": {
  "n": 49,
  "mean": 190.67,
  "p25": 160.0,
  "median": 196.0,
  "p75": 228.0
 },
 "2023": {
  "n": 55,
  "mean": 184.07,
  "p25": 157.0,
  "median": 190.0,
  "p75": 215.5
 },
 "2024": {
  "n": 53,
  "mean": 199.23,
  "p25": 174.0,
  "median": 204.0,
  "p75": 222.0
 },
 "2025": {
  "n": 53,
  "mean": 173.17,
  "p25": 148.0,
  "median": 175.0,
  "p75": 206.0
 },
 "2026": {
  "n": 136,
  "mean": 184.02,
  "p25": 158.0,
  "median": 180.5,
  "p75": 211.25
 }
}
```

### abstract_words_best_papers
```json
{
 "n": 12,
 "mean": 178.58,
 "p25": 148.5,
 "median": 179.5,
 "p75": 203.5
}
```

### abstract_cue_pct_of_papers
```json
{
 "problem_pivot (however/unfortunately/but/yet)": 85.5,
 "prior_work (existing/prior/state-of-the-art/current)": 70.5,
 "insight (key insight/observe/observation/we find)": 40.2,
 "we_verb_present (we present/propose/design/introduce/build)": 72.8,
 "named_system (X is a/provides/...)": 4.6,
 "implementation_eval (implement/evaluate/deploy/experiments)": 82.4,
 "quant_speedup (3.2x / 3.2×)": 46.8,
 "production/real-world": 36.7
}
```

### abstract_cue_pct_by_year
```json
{
 "2022": {
  "insight (key insight/observe/observation/we find)": 34.7,
  "quant_speedup (3.2x / 3.2×)": 42.9,
  "production/real-world": 30.6
 },
 "2023": {
  "insight (key insight/observe/observation/we find)": 38.2,
  "quant_speedup (3.2x / 3.2×)": 54.5,
  "production/real-world": 30.9
 },
 "2024": {
  "insight (key insight/observe/observation/we find)": 34.0,
  "quant_speedup (3.2x / 3.2×)": 45.3,
  "production/real-world": 32.1
 },
 "2025": {
  "insight (key insight/observe/observation/we find)": 34.0,
  "quant_speedup (3.2x / 3.2×)": 34.0,
  "production/real-world": 30.2
 },
 "2026": {
  "insight (key insight/observe/observation/we find)": 47.8,
  "quant_speedup (3.2x / 3.2×)": 50.7,
  "production/real-world": 45.6
 }
}
```

### abstract_last_sentence_has_numbers_pct
```json
59.8
```

### abstract_has_numbers_pct
```json
80.3
```

### abstract_vague_word_per_1000w
```json
2.83
```

### abstract_vague_top
```json
[
 [
  "novel",
  94
 ],
 [
  "significantly",
  41
 ],
 [
  "highly",
  31
 ],
 [
  "very",
  6
 ],
 [
  "extremely",
  5
 ],
 [
  "dramatically",
  4
 ],
 [
  "tremendous",
  1
 ]
]
```

### abstract_first_words_top
```json
[
 [
  "This paper",
  16
 ],
 [
  "We present",
  10
 ],
 [
  "With the",
  7
 ],
 [
  "In this",
  5
 ],
 [
  "We introduce",
  4
 ],
 [
  "The increasing",
  3
 ],
 [
  "Serverless computing",
  3
 ],
 [
  "The rapid",
  3
 ],
 [
  "Machine learning",
  3
 ],
 [
  "Large Language",
  3
 ],
 [
  "Distributed systems",
  2
 ],
 [
  "Due to",
  2
 ],
 [
  "As the",
  2
 ],
 [
  "Multi-version concurrency",
  2
 ],
 [
  "Datacenter applications",
  2
 ]
]
```

### best_paper_titles
- 2022 `osdi22-wang`: MemLiner: Lining up Tracing and Application for a Far-Memory-Friendly Runtime
- 2022 `osdi22-zhong`: XRP: In-Kernel Storage Functions with eBPF
- 2023 `osdi23-berger`: Triangulating Python Performance Issues with SCALENE
- 2023 `osdi23-sadok`: Ensō: A Streaming Interface for NIC-Application Communication
- 2024 `osdi24-chow`: ServiceLab: Preventing Tiny Performance Regressions at Hyperscale through Pre-Production Testing
- 2024 `osdi24-zhou`: VeriSMo: A Verified Security Module for Confidential VMs
- 2024 `osdi24-sun-xudong`: Anvil: Verifying Liveness of Cluster Management Controllers
- 2025 `osdi25-zhang-tony`: Basilisk: Using Provenance Invariants to Automate Proofs of Undecidable Protocols
- 2025 `osdi25-schuermann`: Building Bridges: Safe Interactions with Foreign Languages through Omniglot
- 2026 `osdi26-chen-luofan`: Teaching the Old Dog New Tricks: Building Efficient Data Pipelines for Large-Scale LLM Pre-Training (Operational Systems)
- 2026 `osdi26-lin-li`: ValScope: Value-Semantics-Aware Metamorphic Testing for Detecting Logical Bugs in DBMSs
- 2026 `osdi26-lamprou`: Controlling Opaque-Component Effects with Semisolates and Try

## Full-text structure & style
### n_fulltext
```json
60
```

### n_parsed
```json
56
```

### sections_total
```json
{
 "n": 56,
 "mean": 7.39,
 "p25": 7.0,
 "median": 7.0,
 "p75": 8.0
}
```

### words_total
```json
{
 "n": 56,
 "mean": 13969.25,
 "p25": 12840.25,
 "median": 14109.0,
 "p75": 14695.75
}
```

### intro_paragraphs
```json
{
 "n": 56,
 "mean": 5.21,
 "p25": 4.0,
 "median": 4.0,
 "p75": 6.0
}
```

### intro_words
```json
{
 "n": 56,
 "mean": 1310.93,
 "p25": 1049.5,
 "median": 1216.5,
 "p75": 1467.25
}
```

### intro_has_contrib_pct
```json
44.6
```

### intro_bullets_when_present
```json
{
 "n": 24,
 "mean": 4.58,
 "p25": 3.0,
 "median": 3.0,
 "p75": 4.0
}
```

### intro_mentions_fig1_pct
```json
53.6
```

### sysname_first_pos_in_intro_median
```json
0.45
```

### word_share_pct_by_section_type
```json
{
 "Introduction": {
  "n": 56,
  "mean": 11.69,
  "p25": 9.48,
  "median": 10.89,
  "p75": 12.5
 },
 "Background/Motivation": {
  "n": 56,
  "mean": 5.89,
  "p25": 0.0,
  "median": 3.72,
  "p75": 10.56
 },
 "Design/Overview": {
  "n": 56,
  "mean": 9.02,
  "p25": 0.0,
  "median": 0.0,
  "p75": 18.45
 },
 "Other design/technique": {
  "n": 56,
  "mean": 45.64,
  "p25": 24.06,
  "median": 47.07,
  "p75": 72.15
 },
 "Implementation": {
  "n": 56,
  "mean": 5.46,
  "p25": 0.0,
  "median": 0.0,
  "p75": 6.03
 },
 "Evaluation": {
  "n": 56,
  "mean": 14.89,
  "p25": 0.0,
  "median": 15.81,
  "p75": 23.73
 },
 "Related Work": {
  "n": 56,
  "mean": 4.33,
  "p25": 0.0,
  "median": 3.36,
  "p75": 4.81
 },
 "Discussion/Limitations": {
  "n": 56,
  "mean": 1.96,
  "p25": 0.0,
  "median": 0.0,
  "p75": 0.49
 },
 "Conclusion": {
  "n": 56,
  "mean": 1.13,
  "p25": 0.0,
  "median": 1.31,
  "p75": 1.75
 }
}
```

### fig_mentions
```json
{
 "n": 56,
 "mean": 37.07,
 "p25": 26.75,
 "median": 39.0,
 "p75": 49.25
}
```

### tab_mentions
```json
{
 "n": 56,
 "mean": 7.79,
 "p25": 3.75,
 "median": 8.0,
 "p75": 11.25
}
```

### section_cross_refs
```json
{
 "n": 56,
 "mean": 24.8,
 "p25": 12.75,
 "median": 22.5,
 "p75": 35.25
}
```

### we_phrases_per_1000w
```json
{
 "n": 56,
 "mean": 6.46,
 "p25": 4.84,
 "median": 6.03,
 "p75": 8.18
}
```

### vague_words_per_1000w
```json
{
 "n": 56,
 "mean": 0.75,
 "p25": 0.46,
 "median": 0.72,
 "p75": 0.97
}
```

### passive_per_1000w
```json
{
 "n": 56,
 "mean": 5.67,
 "p25": 4.48,
 "median": 5.44,
 "p75": 6.89
}
```

### eval_rq_pct
```json
28.6
```

### has_ablation_pct
```json
51.8
```

### has_limitations_pct
```json
78.6
```

### lines_of_code_pct
```json
53.6
```

### best_vs_other
```json
{
 "words_total": {
  "best_mean": 13507.09,
  "other_mean": 14082.22
 },
 "intro_paras": {
  "best_mean": 4.91,
  "other_mean": 5.29
 },
 "fig_mentions": {
  "best_mean": 25.09,
  "other_mean": 40
 },
 "sec_refs": {
  "best_mean": 24.36,
  "other_mean": 24.91
 },
 "we_per_1000": {
  "best_mean": 6.76,
  "other_mean": 6.38
 },
 "vague_per_1000": {
  "best_mean": 0.75,
  "other_mean": 0.75
 },
 "n_sections": {
  "best_mean": 7.09,
  "other_mean": 7.47
 }
}
```

### top_level_title_words
```json
[
 [
  "introduction",
  56
 ],
 [
  "evaluation",
  35
 ],
 [
  "conclusion",
  35
 ],
 [
  "related work",
  34
 ],
 [
  "implementation",
  14
 ],
 [
  "background",
  10
 ],
 [
  "background and motivation",
  7
 ],
 [
  "discussion",
  7
 ],
 [
  "motivation",
  5
 ],
 [
  "case studies",
  3
 ],
 [
  "redundant branch structures",
  3
 ],
 [
  "system design",
  2
 ],
 [
  "concluding remarks",
  2
 ],
 [
  "acknowledgments",
  2
 ],
 [
  "acknowledgements",
  2
 ],
 [
  "background and related work",
  2
 ],
 [
  "notify the user",
  2
 ],
 [
  "acknowledgment",
  2
 ],
 [
  "design",
  2
 ],
 [
  "memliner design and implementation",
  1
 ],
 [
  "m ark l ive b it m ap(o)",
  1
 ],
 [
  "unmodified jvm pre-gc",
  1
 ],
 [
  "design challenges and principles",
  1
 ],
 [
  "application",
  1
 ],
 [
  "number of threads",
  1
 ],
 [
  "cpu profiling",
  1
 ],
 [
  "memory and copy volume profiling",
  1
 ],
 [
  "gpu profiling",
  1
 ],
 [
  "gui design and implementation",
  1
 ],
 [
  "m1 m2",
  1
 ],
 [
  "efficient notifications",
  1
 ],
 [
  "number of cores",
  1
 ],
 [
  "servicelab from a user’s perspective",
  1
 ],
 [
  "applications tested by servicelab",
  1
 ],
 [
  "production experience",
  1
 ],
 [
  "machine-model layer",
  1
 ],
 [
  "implementing controllers",
  1
 ],
 [
  "eventually stable reconciliation (esr)",
  1
 ],
 [
  "anvil",
  1
 ],
 [
  "proving the esr theorem",
  1
 ]
]
```

### section_sequences_top
```json
[
 [
  "Introduction > Other design/technique > Design/Overview > Implementation > Evaluation > Related Work > Conclusion",
  3
 ],
 [
  "Introduction > Background/Motivation > Other design/technique > Related Work > Conclusion",
  3
 ],
 [
  "Introduction > Background/Motivation > Other design/technique > Evaluation",
  2
 ],
 [
  "Introduction > Other design/technique > Implementation > Related Work > Conclusion",
  2
 ],
 [
  "Introduction > Background/Motivation > Other design/technique > Evaluation > Conclusion",
  2
 ],
 [
  "Introduction > Background/Motivation > Other design/technique > Discussion/Limitations > Conclusion",
  2
 ],
 [
  "Introduction > Background/Motivation > Other design/technique",
  2
 ],
 [
  "Introduction > Background/Motivation > Other design/technique > Implementation > Evaluation",
  2
 ]
]
```

### evaluation_section_number_median
```json
5.0
```
