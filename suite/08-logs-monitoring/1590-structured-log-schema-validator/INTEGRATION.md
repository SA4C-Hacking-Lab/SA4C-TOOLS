# Integration contract — structured-log-schema-validator

- Component ID: 1590
- Entrypoint: `structured_log_schema_validator.py`
- Runtime: Python 3.9+
- Dependencies: Python standard library only
- Input: explicit local file or CLI argument
- Side effects: none; read-only analysis
- Output: JSON to stdout; diagnostics to stderr; non-zero exit on invalid input where applicable.
