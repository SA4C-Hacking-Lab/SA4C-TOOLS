# 1561 — yaml-duplicate-key-auditor

**Package:** `yaml-duplicate-key-auditor`  
**Version:** `0.1.0`  
**Category:** Programming Language & Development Tools

## Purpose
Detect duplicate mapping keys in YAML-like indentation blocks using a conservative, dependency-free scanner.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m yaml_duplicate_key_auditor --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m yaml_duplicate_key_auditor --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
