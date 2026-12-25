# 1548 — Tls Certificate Inspector

**Package:** `tls-certificate-inspector`  
**Version:** `0.1.0`  
**Category:** Defensive Cybersecurity & Authorized Testing

## Purpose
Inspect a local PEM certificate and report subject, issuer, validity and fingerprint without network access.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m tls_certificate_inspector --help
```

## Examples
```bash
python -m tls_certificate_inspector --help
```

## Help
Help provides purpose, available operations, options and examples. All help output ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Local, bounded inspection. No exploit execution, credential transmission or remote scanning. Review findings before taking action.
