# 1533 — Jsonl Integrity Checker

**Package:** `jsonl-integrity-checker`  
**Version:** `0.1.0`  
**Category:** Data Engineering Applications

## Purpose
Validate JSON Lines records, report malformed line numbers, and optionally produce a deterministic SHA-256 digest.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m jsonl_integrity_checker --help
```

## Examples
```bash
python -m jsonl_integrity_checker events.jsonl --sha256
python -m jsonl_integrity_checker events.jsonl --max-errors 10
```

## Help
```bash
python -m jsonl_integrity_checker --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
