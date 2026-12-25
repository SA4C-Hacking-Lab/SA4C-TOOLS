# 1511 — JSON Schema Validator

**Package:** `json-schema-validator`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Validate JSON data against a practical JSON Schema subset (types, required properties, properties, items, enum, and numeric/string bounds).

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m json_schema_validator data.json schema.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
