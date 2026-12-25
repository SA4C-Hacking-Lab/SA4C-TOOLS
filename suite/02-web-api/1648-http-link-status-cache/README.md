# 1648 — Http Link Status Cache

**Language:** Python 3.10+  
**Dependencies:** Python standard library only

## Purpose
Validate URL syntax and maintain a local cache of supplied status observations.

## Usage
```bash
python -m http_link_status_cache --help
```

## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations
Static/text-level analyzers are conservative and are not substitutes for official ecosystem parsers or runtime validation.
