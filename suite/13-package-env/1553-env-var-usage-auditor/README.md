# 1553 — Environment Variable Usage Auditor

**Package:** `env-var-usage-auditor`  
**Version:** `0.1.0`  
**Category:** Development Productivity

## Purpose
Compare environment variable references in source files with a declared environment template.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m env_var_usage_auditor --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m env_var_usage_auditor --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
