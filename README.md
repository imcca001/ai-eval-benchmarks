# ai-eval-benchmarks

Public code, schemas, fictional specs, and evaluation scripts for two small Apache 2.0 frontier-model benchmarks published on Kaggle in December 2026.

These are applied evaluation harnesses built around concrete failure modes I kept seeing in production software: written prose rules leaking edge cases, parallel API rate limits masquerading as 0% model scores, and model-based judges missing defects human reviewers caught.

## Repository layout

- `brief-compliance/` — Code and fictional specs for [CPG Brief Compliance: Shared State vs. Raw Prompts](https://www.kaggle.com/benchmarks/ianlenny/cpg-brief-compliance-shared-state-vs-raw-prompts) ([Dataset](https://www.kaggle.com/datasets/ianlenny/cpg-brief-and-copy-compliance))
  - `brief_preflight.py` — Zero-dependency deterministic validator (517 lines) checking schema fields, enums, word caps, offer tokens, room/style constraints, and brand rule bans
  - `brief_schema.json` — Expected structured output schema
  - `brief_cases.jsonl` — 30 fictional campaign scenarios across three synthetic brands (`cairn-mineral`, `krag-nutrition`, `fen-and-oat`)
  - `specs/` — `universal.json` and per-brand JSON rule files
  - `agency_prose_sop.md` — Written prose rulebook baseline (Task 2)
  - `results_6models_v2.json` — Completed evaluation results across 6 models (537 completed briefs)
  - `kaggle_notebooks/` — Task 1–3 Kaggle benchmark notebooks and Python sources
- `visual-spec-qa/` — Evaluation notebooks and synthetic ad generation scripts for [CPG Visual Spec Compliance & Multimodal Defect QA](https://www.kaggle.com/benchmarks/ianlenny/cpg-visual-spec-compliance-and-multimodal-defect-qa)
  - `kaggle_notebooks/` — Task 1–3 Kaggle benchmark notebooks and Python sources (full frame, 1:1 crops, full context + crops)
  - `scripts/` — Synthetic pair generation script (`build_benchmark_ads.py`) and macOS cutout utility (`lift_subject.swift`)
  - Large image archives are hosted on Kaggle rather than committed to Git.
- `tests/` — Deterministic unit tests for `brief_preflight.py`

## Summary of recorded results

### 1. Brief compliance (`brief-compliance/results_6models_v2.json`)

Six models evaluated across 30 scenarios in three conditions (537 completed briefs; Task 1 had 27/30 completed runs on Claude Opus 5.5, 177/180 total):

| Model | Task 1: Raw prompt | Task 2: Prose SOP | Task 3: Structured state (Pass 1 → Pass 2) |
| :--- | ---: | ---: | ---: |
| GPT-6.2 Astra | 17 / 30 | 28 / 30 | 27 / 30 → 30 / 30 |
| Gemini 3.8 Flash | 8 / 30 | 28 / 30 | 24 / 30 → 30 / 30 |
| Grok 4.7 | 5 / 30 | 30 / 30 | 23 / 30 → 30 / 30 |
| Claude Opus 5.5 | 3 / 27 | 28 / 30 | 23 / 30 → 30 / 30 |
| Gemini 4 Hydrogen | 0 / 30 | 30 / 30 | 22 / 30 → 30 / 30 |
| Gemini 4 Neon | 1 / 30 | 29 / 30 | 24 / 30 → 30 / 30 |

Key observations and limits:
- Across all six models, 173/180 briefs passed the automated validator under the written prose SOP (7 failures across 180 briefs) using 2,575,388 input tokens.
- Under single-brand JSON state with one repair turn, 143/180 passed on Pass 1 and 180/180 passed on Pass 2 using 1,195,786 input tokens (about 53.6% fewer input tokens than Task 2).
- Passing `brief_preflight.py` establishes compliance with the encoded checks only; it does not independently establish overall creative quality.

### 2. Visual spec QA (`visual-spec-qa/`)

Six vision models evaluated on 30 pairs of defective vs. corrected synthetic ads (60 ads total). Adding 1:1 close-ups, 360px mobile previews, product references, and offer rules increased Claude Opus 5.5 paired accuracy from 73.3% (22/30) to 86.7% (26/30) on this test set.

Harness bug caught during runs: parallel requests triggered HTTP 429 rate limits that silently recorded as 0% model scores. The notebooks switched to sequential retries with backoff and a 90% completion threshold before scoring (note: a 90% threshold still permits missing cases and should be checked for non-random drop-outs before trusting rankings).

## Live Benchmarks & Datasets

- [CPG Brief Compliance: Shared State vs. Raw Prompts (Kaggle Benchmark)](https://www.kaggle.com/benchmarks/ianlenny/cpg-brief-compliance-shared-state-vs-raw-prompts) · [Dataset](https://www.kaggle.com/datasets/ianlenny/cpg-brief-and-copy-compliance)
- [CPG Visual Spec Compliance & Multimodal Defect QA (Kaggle Benchmark)](https://www.kaggle.com/benchmarks/ianlenny/cpg-visual-spec-compliance-and-multimodal-defect-qa)

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

`brief_preflight.py` uses only the Python standard library.

## License

Apache License 2.0. See [LICENSE](LICENSE).
