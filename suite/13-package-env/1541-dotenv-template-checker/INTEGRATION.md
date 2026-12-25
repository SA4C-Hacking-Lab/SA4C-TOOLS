# Integration Contract — 1541 dotenv-template-checker

- Package ID: `1541`
- Stable ID: `org.sa4c.portfolio-b.dotenv-template-checker`
- Entry point: `python -m dotenv_template_checker`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
