# 1506 — Dataset Drift Monitor

**Package:** `dataset-drift-monitor`  
**Version:** `0.1.0`  
**Category:** AI, Machine Learning & AI Productivity

## Purpose
Compare two CSV snapshots and flag shifts in numeric means and categorical value proportions.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m dataset_drift_monitor reference.csv latest.csv --threshold 0.15
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
