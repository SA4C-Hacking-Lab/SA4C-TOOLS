# 1504 — CSV Data Profiler

**Package:** `csv-data-profiler`  
**Version:** `0.1.0`  
**Category:** Database & Data Engineering Applications

## Purpose
Profile CSV columns for missingness, distinct values, numeric ranges, and basic data quality signals.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m csv_data_profiler ./customers.csv
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
