# 1566 — prometheus-rule-auditor

**Package:** `prometheus-rule-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Inspect Prometheus rule YAML text for repeated alert names, missing expressions, and absent severity labels.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m prometheus_rule_auditor --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m prometheus_rule_auditor --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
