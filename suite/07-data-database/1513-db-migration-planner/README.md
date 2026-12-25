# 1513 — Database Migration Planner

**Package:** `db-migration-planner`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Compare two normalized JSON table definitions and produce a human-reviewable migration plan for added/removed tables and columns.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m db_migration_planner before.json after.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
