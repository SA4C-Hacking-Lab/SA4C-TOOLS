# JSON Schema required-field checker

**Package ID:** 1657  
**Command:** `json_schema_required_field_checker`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Check JSON data against a JSON Schema required-field and basic type constraints.

## Operations
- Required fields
- Basic JSON types
- Nested object properties and array items

## Usage
```bash
python json_schema_required_field_checker.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Intentionally supports required, properties, items, and basic types only; not a complete JSON Schema implementation. Use a standards-compliant validator for production contracts.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
