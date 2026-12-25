# 1649 — Python License Metadata Auditor

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Inspect Python project license metadata in pyproject.toml.

## Usage
```bash
python -m python_license_metadata_auditor --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
