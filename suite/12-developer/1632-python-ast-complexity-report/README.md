# 1632 — Python Ast Complexity Report

**Package:** `python-ast-complexity-report`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Report Python function and class complexity indicators using the AST module.

## Usage
```bash
python -m python_ast_complexity_report --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
