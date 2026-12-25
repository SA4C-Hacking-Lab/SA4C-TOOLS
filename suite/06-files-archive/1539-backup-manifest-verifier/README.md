# 1539 — Backup Manifest Verifier

**Package:** `backup-manifest-verifier`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Verify files against a SHA-256 manifest and report missing, mismatched and unlisted files without modifying backups.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m backup_manifest_verifier --help
```

## Examples
```bash
python -m backup_manifest_verifier ./backup ./backup.sha256
python -m backup_manifest_verifier ./backup ./backup.sha256 --json
```

## Help
```bash
python -m backup_manifest_verifier --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
