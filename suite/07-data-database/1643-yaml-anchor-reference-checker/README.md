# 1643 — Yaml Anchor Reference Checker

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Check YAML text for anchor and alias reference consistency.

## Usage
```bash
python -m yaml_anchor_reference_checker --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
