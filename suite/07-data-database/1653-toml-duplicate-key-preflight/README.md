# TOML duplicate-key preflight

**Package ID:** 1653  
**Command:** `toml_duplicate_key_preflight`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Parse TOML with the standard library to detect invalid syntax and duplicate keys.

## Operations
- TOML syntax validation
- Duplicate-key rejection by parser
- Top-level key count

## Usage
```bash
python toml_duplicate_key_preflight.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Uses Python 3.11+ tomllib parser. Parser errors identify duplicate keys and syntax issues; no rewriting.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
