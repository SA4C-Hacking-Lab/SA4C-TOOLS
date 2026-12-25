# 1529 — Csv Schema Drift

**Package:** `csv-schema-drift`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Compare CSV headers and inferred coarse column types between two snapshots to identify schema additions, removals, and type shifts.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m csv_schema_drift before.csv after.csv
```

## Help
```bash
python -m csv_schema_drift --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
