# 1540 — Docker Context Auditor

**Package:** `docker-context-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Review a Docker build context and .dockerignore rules for likely secret, credential and bulky-directory exposure.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m docker_context_auditor --help
```

## Examples
```bash
python -m docker_context_auditor .
python -m docker_context_auditor . --json
```

## Help
```bash
python -m docker_context_auditor --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
