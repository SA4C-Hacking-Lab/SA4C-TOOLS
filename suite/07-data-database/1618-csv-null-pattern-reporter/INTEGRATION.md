# Integration Contract

- Package ID: 1618
- Name: `csv-null-pattern-reporter`
- Entrypoint: `python csv_null_pattern_reporter.py --help`
- Input: local files or explicit CLI values; no network access.
- Output: JSON on stdout where applicable; diagnostics on stderr.
- Exit codes: 0 success, 1 validation finding where applicable, 2 invocation/input error.
- Side effects: read-only; no source files or system configuration are modified.
