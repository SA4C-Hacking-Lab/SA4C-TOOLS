# 1570 — sql-migration-checksum

**Package:** `sql-migration-checksum`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Create and verify a deterministic SHA-256 manifest for ordered SQL migration files, detecting content changes and missing files.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m sql_migration_checksum --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m sql_migration_checksum --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
