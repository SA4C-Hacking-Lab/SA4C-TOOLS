# Integration Contract — 1553

- Package ID: `1553`
- Command: `env-var-usage-auditor`
- Entry point: `python -m env_var_usage_auditor`
- Input: local user-supplied files only.
- Output: human-readable report; non-zero exit on invalid input or strict findings where applicable.
- Runtime: Python standard library only.
- No network calls, privilege escalation, or destructive operations.
