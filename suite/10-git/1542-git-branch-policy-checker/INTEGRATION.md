# Integration Contract — 1542 git-branch-policy-checker

- Package ID: `1542`
- Stable ID: `org.sa4c.portfolio-b.git-branch-policy-checker`
- Entry point: `python -m git_branch_policy_checker`
- Runtime: Python 3.10+, standard library only.
- Input: local paths and explicit CLI options.
- Output: human-readable text or JSON when `--json` is available.
- Side effects: read-only except `release-note-assembler`, which writes only when `--output` is explicitly supplied.
- Status: PROVISIONAL pending Portfolio A registry/schema validation.
