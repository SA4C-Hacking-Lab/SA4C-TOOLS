# 1555 — Pyproject Metadata Checker

**Package:** `pyproject-metadata-checker`  
**Version:** `0.1.0`  
**Category:** Programming & Development

## Purpose
Validate essential project metadata and common packaging fields in pyproject.toml.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m pyproject_metadata_checker --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m pyproject_metadata_checker --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
