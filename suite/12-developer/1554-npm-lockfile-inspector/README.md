# 1554 — NPM Lockfile Inspector

**Package:** `npm-lockfile-inspector`  
**Version:** `0.1.0`  
**Category:** Web & API Engineering

## Purpose
Check package-lock JSON structure and summarize dependency counts without installing packages.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m npm_lockfile_inspector --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m npm_lockfile_inspector --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
