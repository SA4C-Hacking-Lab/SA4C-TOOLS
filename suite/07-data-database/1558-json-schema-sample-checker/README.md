# 1558 — JSON Schema Sample Checker

**Package:** `json-schema-sample-checker`  
**Version:** `0.1.0`  
**Category:** Web & API Engineering

## Purpose
Validate JSON samples against a practical subset of JSON Schema keywords.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m json_schema_sample_checker --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m json_schema_sample_checker --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
