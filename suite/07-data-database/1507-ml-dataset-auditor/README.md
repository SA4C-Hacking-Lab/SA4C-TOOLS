# 1507 — Machine Learning Dataset Auditor

**Package:** `ml-dataset-auditor`  
**Version:** `0.1.0`  
**Category:** AI, Machine Learning & AI Productivity

## Purpose
Audit a CSV training dataset for target imbalance, duplicate rows, missing values, and high-cardinality columns.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m ml_dataset_auditor ./training.csv --target label
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
