# npm lockfile metadata auditor

**Package ID:** 1655  
**Command:** `npm_lockfile_metadata_auditor`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Check package-lock.json format version, root package metadata, and dependency sections.

## Operations
- Lockfile version presence/type
- packages object check
- dependencies object check

## Usage
```bash
python npm_lockfile_metadata_auditor.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Structural preflight, not a full npm lockfile schema validator. It does not resolve or install packages.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
