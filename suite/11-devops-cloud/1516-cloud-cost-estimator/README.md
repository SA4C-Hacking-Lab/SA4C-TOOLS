# 1516 — Cloud Usage Cost Estimator

**Package:** `cloud-cost-estimator`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Estimate monthly infrastructure cost from user-supplied unit prices and usage quantities using transparent arithmetic; no cloud account access.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m cloud_cost_estimator usage.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
