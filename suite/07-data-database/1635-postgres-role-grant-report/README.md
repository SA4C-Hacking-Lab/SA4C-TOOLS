# 1635 — Postgres Role Grant Report

**Package:** `postgres-role-grant-report`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Summarize PostgreSQL role and grant statements from SQL files without connecting to a database.

## Usage
```bash
python -m postgres_role_grant_report --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
