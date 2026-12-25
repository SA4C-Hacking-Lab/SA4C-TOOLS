# Integration Contract — 1544 terraform-variable-auditor

- Package ID: `1544`
- Stable ID: `org.sa4c.portfolio-b.terraform-variable-auditor`
- Entry point: `python -m terraform_variable_auditor`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
