# 1568 — source-license-header-checker

**Package:** `source-license-header-checker`  
**Version:** `0.1.0`  
**Category:** Programming Language & Development Tools

## Purpose
Check source files for a required license identifier in the opening comment region and report missing headers.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m source_license_header_checker --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m source_license_header_checker --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
