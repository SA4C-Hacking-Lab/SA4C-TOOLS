# Integration Contract — 1545 python-import-boundary-checker

- Package ID: `1545`
- Stable ID: `org.sa4c.portfolio-b.python-import-boundary-checker`
- Entry point: `python -m python_import_boundary_checker`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
