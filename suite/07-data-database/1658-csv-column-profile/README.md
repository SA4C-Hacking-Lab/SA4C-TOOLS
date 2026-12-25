# CSV column profiler

**Package ID:** 1658  
**Command:** `csv_column_profile`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Summarize CSV columns with row counts, missing values, distinct counts, and sample values.

## Operations
- Row and column summary
- Missing-value counts
- Distinct-value lower bound
- Sample values and JSON output

## Usage
```bash
python csv_column_profile.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Distinct counts are capped at 100,000 unique values per column to bound memory; reported count is a lower bound after the cap.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
