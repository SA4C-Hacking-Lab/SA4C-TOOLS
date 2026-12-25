# Integration Contract — 1547 disk-usage-inventory

- Package ID: `1547`
- Stable ID: `org.sa4c.portfolio-b.disk-usage-inventory`
- Entry point: `python -m disk_usage_inventory`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
