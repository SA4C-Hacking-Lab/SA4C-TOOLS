# 1514 — JSONL Dataset Validator

**Package:** `jsonl-dataset-validator`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Validate line-delimited JSON files, report malformed line numbers, and optionally enforce required keys.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m jsonl_dataset_validator records.jsonl --required id
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
