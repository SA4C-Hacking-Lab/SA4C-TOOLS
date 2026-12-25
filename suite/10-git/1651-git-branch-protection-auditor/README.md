# Git branch protection configuration auditor

**Package ID:** 1651  
**Command:** `git_branch_protection_auditor`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Inspect exported GitHub branch protection JSON for missing review, status-check, and force-push safeguards.

## Operations
- Required PR review configuration
- Required status checks presence
- Force-push and deletion allowances
- Admin enforcement setting

## Usage
```bash
python git_branch_protection_auditor.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
JSON export only; it does not call GitHub APIs or alter repository settings.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
