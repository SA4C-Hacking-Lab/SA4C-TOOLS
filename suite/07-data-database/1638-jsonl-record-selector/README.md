# 1638 — Jsonl Record Selector

**Package:** `jsonl-record-selector`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Select JSONL records using simple field equality filters and emit valid JSONL.

## Usage
```bash
python -m jsonl_record_selector --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
