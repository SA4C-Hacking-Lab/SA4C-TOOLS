# 1634 — Docker Compose Env Auditor

**Package:** `docker-compose-env-auditor`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Find unresolved environment-variable references in Compose YAML text using a conservative parser.

## Usage
```bash
python -m docker_compose_env_auditor --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
