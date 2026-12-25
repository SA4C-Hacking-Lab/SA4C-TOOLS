# 1639 — Release Artifact Checksum

**Package:** `release-artifact-checksum`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Generate and verify SHA-256 manifests for release artifact directories.

## Usage
```bash
python -m release_artifact_checksum --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
