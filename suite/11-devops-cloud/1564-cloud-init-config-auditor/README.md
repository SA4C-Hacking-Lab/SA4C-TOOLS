# 1564 — cloud-init-config-auditor

**Package:** `cloud-init-config-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Perform conservative static checks on cloud-init text for disabled SSH password authentication, root login, and risky package-update settings.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m cloud_init_config_auditor --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m cloud_init_config_auditor --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
