# 1508 — Containerfile Security Auditor

**Package:** `containerfile-auditor`  
**Version:** `0.1.0`  
**Category:** Defensive Cybersecurity Applications

## Purpose
Perform read-only static checks on Dockerfile/Containerfile text for risky build and runtime patterns.

## Requirements
- Python 3.10+
- Standard library only

## Usage
```bash
python -m containerfile_auditor ./Dockerfile
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
This is an application-level tool. It does not provide a package manager, runtime, shell, dependency resolver, or core command engine.
