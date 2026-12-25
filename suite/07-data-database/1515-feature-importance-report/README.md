# 1515 — Feature Importance Report

**Package:** `feature-importance-report`  
**Version:** `0.1.0`  
**Category:** AI, Machine Learning & AI Productivity

## Purpose
Summarize supplied model feature-importance scores with normalized shares and a deterministic ranked report; it does not train models.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m feature_importance_report scores.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
