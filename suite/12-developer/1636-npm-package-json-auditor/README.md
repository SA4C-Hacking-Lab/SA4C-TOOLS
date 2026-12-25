# 1636 — Npm Package Json Auditor

**Package:** `npm-package-json-auditor`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Audit package.json metadata, scripts, and dependency declarations.

## Usage
```bash
python -m npm_package_json_auditor --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
