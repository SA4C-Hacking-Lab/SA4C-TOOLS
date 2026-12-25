# Integration Contract

- Package ID: 1617
- Name: `junit-flaky-test-detector`
- Entrypoint: `python junit_flaky_test_detector.py --help`
- Input: local files or explicit CLI values; no network access.
- Output: JSON on stdout where applicable; diagnostics on stderr.
- Exit codes: 0 success, 1 validation finding where applicable, 2 invocation/input error.
- Side effects: read-only; no source files or system configuration are modified.
