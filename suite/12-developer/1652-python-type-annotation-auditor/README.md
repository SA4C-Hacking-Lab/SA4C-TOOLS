# Python type annotation auditor

**Package ID:** 1652  
**Command:** `python_type_annotation_auditor`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Report functions and arguments that lack annotations using Python AST without importing the target code.

## Operations
- Function and async-function arguments
- Return annotations
- Source line reporting

## Usage
```bash
python python_type_annotation_auditor.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
AST-based report; no auto-fixes. Decorators, overload semantics, and project-specific typing policy are not inferred.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
