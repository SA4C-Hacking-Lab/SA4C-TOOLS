# Integration Contract — 1549 sqlite-integrity-inspector

- Package ID: `1549`
- Stable ID: `org.sa4c.portfolio-b.sqlite-integrity-inspector`
- Entry point: `python -m sqlite_integrity_inspector`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
