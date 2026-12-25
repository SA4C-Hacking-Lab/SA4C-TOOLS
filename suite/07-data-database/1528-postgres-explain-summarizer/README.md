# 1528 — Postgres Explain Summarizer

**Package:** `postgres-explain-summarizer`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Summarize PostgreSQL EXPLAIN FORMAT JSON plans by node type, estimated rows, and sequential-scan occurrences without executing SQL.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m postgres_explain_summarizer explain.json
```

## Help
```bash
python -m postgres_explain_summarizer --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
