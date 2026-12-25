# 1503 — API Contract Change Analyzer

**Package:** `api-contract-diff`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Compare two OpenAPI JSON documents and report removed paths or methods as potential breaking changes.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m api_contract_diff ./openapi-v1.json ./openapi-v2.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
