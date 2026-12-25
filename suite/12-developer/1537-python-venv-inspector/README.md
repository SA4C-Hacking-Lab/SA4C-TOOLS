# 1537 — Python Venv Inspector

**Package:** `python-venv-inspector`  
**Version:** `0.1.0`  
**Category:** Programming & Development Applications

## Purpose
Inspect a Python virtual environment for interpreter metadata, installed distributions and broken/missing interpreter paths.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m python_venv_inspector --help
```

## Examples
```bash
python -m python_venv_inspector .venv
python -m python_venv_inspector .venv --json
```

## Help
```bash
python -m python_venv_inspector --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
