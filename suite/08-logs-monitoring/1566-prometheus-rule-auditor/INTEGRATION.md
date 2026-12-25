# Integration Contract — 1566

- Package ID: `1566`
- Command module: `python -m prometheus_rule_auditor`
- Entry point: `prometheus_rule_auditor:main`
- Input: local files or explicit CLI arguments only.
- Output: human-readable report to stdout; diagnostics to stderr.
- Exit codes: `0` success/no findings; `1` policy findings or verification mismatch where applicable; `2` input/usage error.
- Runtime: Python 3.11+, standard library only.
- The package does not invoke remote services or modify input files (except manifest output in build mode for package 1570).
