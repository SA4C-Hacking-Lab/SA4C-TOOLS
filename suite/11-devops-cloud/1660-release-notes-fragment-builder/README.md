# Release notes fragment builder

**Package ID:** 1660  
**Command:** `release_notes_fragment_builder`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Combine a JSON list of categorized release-note fragments into readable Markdown.

## Operations
- Category grouping
- Markdown heading and bullet generation
- File output or stdout

## Usage
```bash
python release_notes_fragment_builder.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Accepts a JSON array of objects with category and text. It does not infer changes from Git history.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
