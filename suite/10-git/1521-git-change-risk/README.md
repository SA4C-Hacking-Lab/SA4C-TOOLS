# 1521 — Git Change Risk

**Package:** `git-change-risk`  
**Version:** `0.1.0`  
**Category:** Programming Language & Development Tools

## Purpose
Summarize a Git diff text export by changed-file count, additions, deletions, and risky file-path signals without invoking Git.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
git diff --no-ext-diff --unified=0 HEAD~1..HEAD > change.diff
python -m git_change_risk change.diff
```

## Help
```bash
python -m git_change_risk --help
```
The command help includes purpose, arguments/options, and examples where applicable, and ends with the required SA4C package attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Read-only with respect to source inputs unless an explicit output file is requested. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
