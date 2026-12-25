# 1532 — Webhook Signature Verifier

**Package:** `webhook-signature-verifier`  
**Version:** `0.1.0`  
**Category:** Web & API Engineering Applications

## Purpose
Verify locally supplied webhook payload signatures using HMAC-SHA256; never sends payloads over a network.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m webhook_signature_verifier --help
```

## Examples
```bash
python -m webhook_signature_verifier payload.bin --secret "$WEBHOOK_SECRET" --signature "sha256=<hex-digest>"
```

## Help
```bash
python -m webhook_signature_verifier --help
```
Help includes purpose, operations, flags/options and examples, and ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Read-only static/local analysis. No remote scanning, exploit execution, credential transmission, or source modification. Review findings before applying changes.
