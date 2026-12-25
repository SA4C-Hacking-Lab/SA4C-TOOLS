# Integration Contract

- Package ID: 1630
- Name: `archive-member-path-auditor`
- Entrypoint: `python archive_member_path_auditor.py --help`
- Input: explicitly supplied local files or CLI values.
- Output: JSON on stdout; diagnostics on stderr.
- Exit codes: 0 success, 1 validation finding where applicable, 2 invocation/input error.
- Side effects: read-only; no source files or system configuration are modified.
- Dependencies: Python standard library only.
