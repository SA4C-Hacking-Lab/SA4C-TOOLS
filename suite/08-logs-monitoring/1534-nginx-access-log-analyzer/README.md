# 1534 — Nginx Access Log Analyzer

**Package:** `nginx-access-log-analyzer`  
**Version:** `0.1.0`  
**Category:** Web & API Engineering Applications

## Purpose
Summarize common/combined-style Nginx access logs by status code, method and request path using a bounded parser.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m nginx_access_log_analyzer --help
```

## Examples
```bash
python -m nginx_access_log_analyzer access.log --top 5
python -m nginx_access_log_analyzer access.log --json
```

## Help
```bash
python -m nginx_access_log_analyzer --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
