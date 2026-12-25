# 1525 — Env File Auditor

**Package:** `env-file-auditor`  
**Version:** `0.1.0`  
**Category:** Defensive Cybersecurity Applications

## Purpose
Inspect dotenv-style files without printing values; identify duplicate keys, malformed assignments, and suspiciously permissive file modes.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m env_file_auditor .env --check-mode
```

## Help
```bash
python -m env_file_auditor --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
