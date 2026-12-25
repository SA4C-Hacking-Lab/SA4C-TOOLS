# 1549 — Sqlite Integrity Inspector

**Package:** `sqlite-integrity-inspector`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Run SQLite integrity and foreign-key checks against a local database in read-only mode.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m sqlite_integrity_inspector --help
```

## Examples
```bash
python -m sqlite_integrity_inspector --help
```

## Help
Help provides purpose, available operations, options and examples. All help output ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Local, bounded inspection. No exploit execution, credential transmission or remote scanning. Review findings before taking action.
