# 1526 — Json Api Response Diff

**Package:** `json-api-response-diff`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Compare JSON API response samples and report added, removed, and type-changed object paths while masking configured sensitive keys.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m json_api_response_diff old.json new.json --mask email,token
```

## Help
```bash
python -m json_api_response_diff --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
