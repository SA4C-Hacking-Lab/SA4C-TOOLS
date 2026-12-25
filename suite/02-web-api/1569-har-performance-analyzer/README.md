# 1569 — har-performance-analyzer

**Package:** `har-performance-analyzer`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Summarize a local HAR 1.2 file by request count, total transfer size, status classes, and slowest requests.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m har_performance_analyzer --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m har_performance_analyzer --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
