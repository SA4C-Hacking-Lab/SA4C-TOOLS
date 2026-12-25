# 1510 — SBOM License & Component Auditor

**Package:** `sbom-license-auditor`  
**Version:** `0.1.0`  
**Category:** Defensive Cybersecurity Applications

## Purpose
Read CycloneDX or SPDX-like JSON SBOMs and report components with missing or potentially restricted license declarations and duplicate identities.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m sbom_license_auditor ./bom.json
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
