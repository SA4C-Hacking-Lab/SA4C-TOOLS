# 1519 — Markdown Link Auditor

**Package:** `markdown-link-auditor`  
**Version:** `0.1.0`  
**Category:** Documentation, Education & Learning Tools

## Purpose
Extract Markdown links and flag malformed or duplicate destinations; it performs no network requests.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m markdown_link_auditor README.md
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
