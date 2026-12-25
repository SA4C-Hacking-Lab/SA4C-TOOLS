# 1631 — Git Worktree Inventory

**Package:** `git-worktree-inventory`  
**Version:** `0.1.0`  
**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Inventory Git worktrees and report their paths and branch metadata.

## Usage
```bash
python -m git_worktree_inventory --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope and limitations
This utility performs focused local inspection. It does not replace the official parser, runtime, database server, or platform-specific validator where those are required.
