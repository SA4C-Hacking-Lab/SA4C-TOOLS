# 1640 — Python Public Api Inventory

**Package:** `python-public-api-inventory`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Inventory public classes and functions from Python source using AST.

## Usage
```bash
python -m python_public_api_inventory --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
