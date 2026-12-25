# PostgreSQL read-only query checker

**Package ID:** 1654  
**Command:** `postgres_query_readonly_checker`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Conservatively reject SQL statements outside a small read-only SELECT/CTE allowlist.

## Operations
- SELECT/WITH allowlist gate
- Common mutation keyword scan
- Multi-statement rejection

## Usage
```bash
python postgres_query_readonly_checker.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Heuristic text check only: SQL dialect features, functions with side effects, quoted identifiers, and procedural constructs may evade or trigger checks. Enforce read-only roles at the database.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
