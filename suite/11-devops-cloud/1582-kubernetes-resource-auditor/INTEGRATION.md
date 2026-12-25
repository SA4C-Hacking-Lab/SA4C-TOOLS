# Integration contract — kubernetes-resource-auditor

- Component ID: 1582
- Entrypoint: `kubernetes_resource_auditor.py`
- Runtime: Python 3.9+
- Dependencies: Python standard library only
- Input: explicit local file or CLI argument
- Side effects: none; read-only analysis
- Output: JSON to stdout; diagnostics to stderr; non-zero exit on invalid input where applicable.
