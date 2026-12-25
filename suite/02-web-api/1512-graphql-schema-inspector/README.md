# 1512 — GraphQL Schema Inspector

**Package:** `graphql-schema-inspector`  
**Version:** `0.1.0`  
**Category:** Web Development & API Engineering

## Purpose
Inspect GraphQL SDL text for duplicate type/field declarations and missing Query root declarations using a conservative lexer.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m graphql_schema_inspector schema.graphql
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope
Application-level utility only. Does not implement package management, runtime, shell, dependency resolution, or the central command engine.
