# 1633 — Toml Config Diff

**Package:** `toml-config-diff`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Compare two TOML configuration files and report added, removed, and changed keys.

## Usage
```bash
python -m toml_config_diff --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
