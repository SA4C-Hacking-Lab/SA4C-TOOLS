# Integration Contract — 1546 release-note-assembler

- Package ID: `1546`
- Stable ID: `org.sa4c.portfolio-b.release-note-assembler`
- Entry point: `python -m release_note_assembler`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
