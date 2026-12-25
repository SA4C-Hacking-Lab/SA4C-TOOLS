# 1644 — Postgres Schema Drift Report

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Compare two PostgreSQL schema snapshots using normalized SQL statements.

## Usage
```bash
python -m postgres_schema_drift_report --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
