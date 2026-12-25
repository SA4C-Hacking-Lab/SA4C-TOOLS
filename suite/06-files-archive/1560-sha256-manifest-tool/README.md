# 1560 — SHA-256 Manifest Tool

**Package:** `sha256-manifest-tool`  
**Version:** `0.1.0`  
**Category:** Defensive Security & Integrity

## Purpose
Create and verify SHA-256 manifests for files in a selected directory.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m sha256_manifest_tool --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m sha256_manifest_tool --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
