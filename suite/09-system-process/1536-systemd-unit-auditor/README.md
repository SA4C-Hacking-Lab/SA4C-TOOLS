# 1536 — Systemd Unit Auditor

**Package:** `systemd-unit-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Inspect systemd unit files for risky privilege, writable-path, execution and hardening settings; static analysis only.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m systemd_unit_auditor --help
```

## Examples
```bash
python -m systemd_unit_auditor my-service.service
```

## Help
```bash
python -m systemd_unit_auditor --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
