# 1531 — Gitignore Auditor

**Package:** `gitignore-auditor`  
**Version:** `0.1.0`  
**Category:** Development & Source Control Applications

## Purpose
Inspect .gitignore patterns, identify duplicate or ineffective rules, and flag common secret/build-artifact omissions without modifying repositories.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m gitignore_auditor --help
```

## Examples
```bash
python -m gitignore_auditor .gitignore
python -m gitignore_auditor .gitignore --json
```

## Help
```bash
python -m gitignore_auditor --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
