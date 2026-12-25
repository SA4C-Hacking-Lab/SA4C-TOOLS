# 1552 — Dockerfile Policy Checker

**Package:** `dockerfile-policy-checker`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps

## Purpose
Inspect Dockerfiles for common maintainability and security hygiene issues.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m dockerfile_policy_checker --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m dockerfile_policy_checker --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
