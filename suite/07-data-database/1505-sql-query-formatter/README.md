# 1505 — SQL Query Formatter

**Package:** `sql-query-formatter`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Normalize SQL whitespace and keyword casing for readable review; it does not execute SQL or rewrite query semantics.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m sql_query_formatter "select id,name from users where active=1"
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
