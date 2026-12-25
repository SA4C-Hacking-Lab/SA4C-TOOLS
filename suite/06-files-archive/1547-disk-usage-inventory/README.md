# 1547 — Disk Usage Inventory

**Package:** `disk-usage-inventory`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Create a deterministic directory size inventory with optional largest-file reporting.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m disk_usage_inventory --help
```

## Examples
```bash
python -m disk_usage_inventory --help
```

## Help
Help provides purpose, available operations, options and examples. All help output ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Local, bounded inspection. No exploit execution, credential transmission or remote scanning. Review findings before taking action.
