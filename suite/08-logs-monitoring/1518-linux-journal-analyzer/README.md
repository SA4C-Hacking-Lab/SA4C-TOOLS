# 1518 — System Journal Analyzer

**Package:** `linux-journal-analyzer`  
**Version:** `0.1.0`  
**Category:** System Administration & Infrastructure Operations

## Purpose
Summarize exported text journal logs by severity and service label, and extract matching time-window lines without modifying logs.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m linux_journal_analyzer journal-export.txt
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
