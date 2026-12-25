# 1501 — Codebase Metrics Analyzer

**Package:** `codebase-metrics`  
**Version:** `0.1.0`  
**Category:** Programming Language & Development Tools

## Purpose
Measure source-tree size, language mix, comment/blank/code lines, and Python symbol counts without modifying files.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m codebase_metrics ./src --json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
