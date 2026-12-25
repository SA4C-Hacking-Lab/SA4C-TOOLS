# Integration Contract

- Package ID: 1622
- Name: `markdown-frontmatter-validator`
- Entrypoint: `python markdown_frontmatter_validator.py --help`
- Input: explicitly supplied local files or CLI values.
- Output: JSON on stdout; diagnostics on stderr.
- Exit codes: 0 success, 1 validation finding where applicable, 2 invocation/input error.
- Side effects: read-only; no source files or system configuration are modified.
- Dependencies: Python standard library only.
