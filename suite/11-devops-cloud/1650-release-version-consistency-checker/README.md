# 1650 — Release Version Consistency Checker

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Compare version declarations across common project metadata files.

## Usage
```bash
python -m release_version_consistency_checker --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
