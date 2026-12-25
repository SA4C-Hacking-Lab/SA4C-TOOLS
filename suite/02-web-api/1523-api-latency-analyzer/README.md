# 1523 — Api Latency Analyzer

**Package:** `api-latency-analyzer`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Calculate request-latency percentiles and error rate from a CSV containing duration_ms and status columns.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m api_latency_analyzer requests.csv --duration duration_ms --status status
```

## Help
```bash
python -m api_latency_analyzer --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
