# 1541 — Dotenv Template Checker

**Package:** `dotenv-template-checker`  
**Version:** `0.1.0`  
**Category:** Development & Productivity Applications

## Purpose
Compare a .env file with a .env.example template and report missing, extra and duplicate keys without printing values.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m dotenv_template_checker --help
```

## Examples
```bash
python -m dotenv_template_checker --help
```

## Help
Help provides purpose, available operations, options and examples. All help output ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Local, bounded inspection. No exploit execution, credential transmission or remote scanning. Review findings before taking action.
