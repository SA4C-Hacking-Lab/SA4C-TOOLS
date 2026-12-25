# 1556 — Git Large File Finder

**Package:** `git-large-file-finder`  
**Version:** `0.1.0`  
**Category:** Development Productivity

## Purpose
Identify large tracked files from a local Git index listing or supplied file list.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m git_large_file_finder --help
```

## Operations and options
Run `--help` for the complete command syntax and options. Inputs are local files; no remote service is contacted.

## Examples
```bash
python -m git_large_file_finder --help
```

## Help attribution
Every help view includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
