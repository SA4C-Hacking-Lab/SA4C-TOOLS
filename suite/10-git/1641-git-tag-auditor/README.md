# 1641 — Git Tag Auditor

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Inspect Git tag names, targets, and annotation metadata.

## Usage
```bash
python -m git_tag_auditor --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
