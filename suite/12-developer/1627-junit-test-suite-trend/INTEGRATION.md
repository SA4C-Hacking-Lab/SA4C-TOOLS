# Integration Contract

- Package ID: 1627
- Name: `junit-test-suite-trend`
- Entrypoint: `python junit_test_suite_trend.py --help`
- Input: explicitly supplied local files or CLI values.
- Output: JSON on stdout; diagnostics on stderr.
- Exit codes: 0 success, 1 validation finding where applicable, 2 invocation/input error.
- Side effects: read-only; no source files or system configuration are modified.
- Dependencies: Python standard library only.
