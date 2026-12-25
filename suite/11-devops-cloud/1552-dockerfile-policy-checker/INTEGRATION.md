# Integration Contract — 1552

- Package ID: `1552`
- Command: `dockerfile-policy-checker`
- Entry point: `python -m dockerfile_policy_checker`
- Input: local user-supplied files only.
- Output: human-readable report; non-zero exit on invalid input or strict findings where applicable.
- Runtime: Python standard library only.
- No network calls, privilege escalation, or destructive operations.
