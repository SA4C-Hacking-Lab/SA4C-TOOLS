# Integration Contract — cron-schedule-auditor

- Package ID: 1535
- Stable ID: `org.sa4c.portfolio-b.cron-schedule-auditor`
- Entry point: `python -m cron_schedule_auditor`
- Input: local paths and/or explicit command-line values.
- Output: human-readable text; JSON where `--json` is supported.
- Exit codes: 0 success/no blocking findings; non-zero validation or findings according to tool behavior.
- Runtime: Python 3.10+, standard library only.
- Side effects: none; input files are never changed.
- Integration status: PROVISIONAL pending Portfolio A registry/schema validation.
