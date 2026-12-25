# 1646 — Kubernetes Image Policy Auditor

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Inspect Kubernetes YAML text for image references and mutable tags.

## Usage
```bash
python -m kubernetes_image_policy_auditor --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
