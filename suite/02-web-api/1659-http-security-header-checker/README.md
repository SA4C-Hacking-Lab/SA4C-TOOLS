# HTTP security header checker

**Package ID:** 1659  
**Command:** `http_security_header_checker`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Evaluate a supplied HTTP response header dump for common browser security headers.

## Operations
- HSTS presence
- CSP presence
- MIME-sniffing protection presence
- Referrer and Permissions policy presence

## Usage
```bash
python http_security_header_checker.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Checks header presence only. It does not fetch URLs, assess directive quality, validate TLS, or account for reverse-proxy behavior.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
