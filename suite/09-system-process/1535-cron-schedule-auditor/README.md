# 1535 — Cron Schedule Auditor

**Package:** `cron-schedule-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Audit five-field cron expressions for field ranges, suspicious step values and high-frequency schedules without executing jobs.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m cron_schedule_auditor --help
```

## Examples
```bash
python -m cron_schedule_auditor "*/5 * * * *"
python -m cron_schedule_auditor --file /etc/cron.d/example
```

## Help
```bash
python -m cron_schedule_auditor --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
