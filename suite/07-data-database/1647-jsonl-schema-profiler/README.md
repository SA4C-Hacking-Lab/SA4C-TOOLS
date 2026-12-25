# 1647 — Jsonl Schema Profiler

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Profile JSONL fields, observed types, and null frequency.

## Usage
```bash
python -m jsonl_schema_profiler --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
