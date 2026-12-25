# 1524 — Requirements Auditor

**Package:** `requirements-auditor`  
**Version:** `0.1.0`  
**Category:** Programming Language & Development Tools

## Purpose
Audit Python requirements files for unpinned versions, duplicate package names, and direct URL/VCS references.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m requirements_auditor requirements.txt
```

## Help
```bash
python -m requirements_auditor --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
