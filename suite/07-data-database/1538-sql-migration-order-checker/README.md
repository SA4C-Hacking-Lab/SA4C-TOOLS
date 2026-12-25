# 1538 — Sql Migration Order Checker

**Package:** `sql-migration-order-checker`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Check SQL migration filenames for duplicate numeric versions, gaps and non-monotonic ordering without executing SQL.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m sql_migration_order_checker --help
```

## Examples
```bash
python -m sql_migration_order_checker ./migrations
python -m sql_migration_order_checker ./migrations --json
```

## Help
```bash
python -m sql_migration_order_checker --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
