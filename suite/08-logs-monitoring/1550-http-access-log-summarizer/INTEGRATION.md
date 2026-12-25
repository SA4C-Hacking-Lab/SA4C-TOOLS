# Integration Contract — 1550 http-access-log-summarizer

- Package ID: `1550`
- Stable ID: `org.sa4c.portfolio-b.http-access-log-summarizer`
- Entry point: `python -m http_access_log_summarizer`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
