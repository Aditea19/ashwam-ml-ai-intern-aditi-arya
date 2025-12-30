# Ashwam Exercise A — Evidence-Grounded Extraction & Evaluation

## Overview
This project implements a deterministic evaluation pipeline for evidence-grounded extraction from free-form health journals. The goal is to objectively evaluate non-canonical extractions using **evidence spans as the anchor**, without relying on fixed vocabularies or canonical labels.

The system prioritizes **safety, restraint, and reproducibility** over recall.

The emphasis of this submission is on evaluation correctness and safety-aware system design rather than extraction model performance.

---

## Design Principles

### Evidence Grounding

Every extracted item must include an `evidence_span` that is a **verbatim substring** of the source journal text.  
If sufficient evidence is not present, the system abstains rather than guessing.

### Determinism

Given the same inputs, the system always produces the same outputs.  
No stochastic components are used in extraction or evaluation.

### Restraint Over Recall

In a sensitive domain such as women’s health, false positives and hallucinations pose higher risk than missed extractions.  
The default extraction strategy is therefore intentionally conservative.

---

## Extraction Strategy

The default execution mode (`run`) uses a **minimal, conservative extractor**:
- Extracts only when evidence is explicit
- Otherwise returns no predictions (abstention)

This is a deliberate design choice. The focus of this exercise is **evaluation correctness and safety**, not extraction sophistication or recall maximization.

---

## Matching & Evaluation

### Object Matching
Predicted objects are matched to gold objects using:
- Domain equality (`symptom | food | emotion | mind`)
- Evidence span overlap (string-based matching)

No canonical labels, ontologies, or embeddings are used.

### Metrics Computed
The evaluator computes:
- Object-level Precision / Recall / F1
- Polarity accuracy (evaluated only on matched objects)
- Bucket accuracy (intensity / arousal / time, when applicable)
- Evidence coverage rate  
  (% of predicted items whose evidence spans appear in the journal text)

Metrics are computed conservatively and only where justified.

---

## Execution Modes

The CLI supports two explicit execution modes.

### 1. `run` — Production-safe mode
```bash
python -m ashwam_eval.cli run --data ./data --out ./out
```
- Uses the conservative extractor
- Prioritizes abstention and safety
- Expected to produce low or zero recall
- Demonstrates safe default behavior

### 2. `validate` — Evaluation validation mode
```bash
python -m ashwam_eval.cli validate --data ./data --out ./out
```
- Uses the provided sample_predictions.jsonl
- Validates matching and scoring logic
- Demonstrates correct metric computation with partial predictions
- This separation mirrors real-world practice: production safety vs evaluation verification.

## Assumptions

- Evidence span overlap is the most objective matching signal available without canonical labels

- Missing predictions for a journal are treated as abstentions, not errors

- Extra fields in prediction outputs (e.g., text) are ignored unless explicitly part of the schema

- All assumptions are handled explicitly and deterministically in code.

## Failure Modes & Mitigations

- Paraphrased evidence not matching gold spans
Conservative string-based matching avoids false positives.

- Negation ambiguity in natural language
Polarity is evaluated only after a successful evidence-based match.

- Over-extraction risk
The default extractor abstains unless evidence is explicit.

- These choices favor safety and auditability over aggressive extraction.

## Project Structure

```
Ashwam_Assignment/
├── ashwam_eval/
│   ├── schema.py
│   ├── extractor.py
│   ├── matcher.py
│   ├── scorer.py
│   └── cli.py
├── data/
│   ├── journals.jsonl
│   ├── gold.jsonl
│   └── sample_predictions.jsonl
├── requirements.txt
└── README.md
```

## Summary

This submission focuses on:

- Evidence-grounded design

- Deterministic evaluation

- Safety-first decision making

- Clear separation between production behavior and evaluation validation

- Explicit handling of partial predictions and schema variability

