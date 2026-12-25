# Kubernetes resource limit auditor

**Package ID:** 1656  
**Command:** `kubernetes_resource_limit_auditor`  
**Language:** Python 3.11+  
**Status:** Provisional integration

## Purpose
Inspect Kubernetes YAML documents for container resource requests and limits.

## Operations
- Multi-document YAML input
- Container requests check
- Container limits check

## Usage
```bash
python kubernetes_resource_limit_auditor.py --help
```

## Options
Run `--help` for command-specific options. Inputs are read locally; this package does not modify source files unless an explicit output option is documented.

## Examples
See `examples/README.md` for the input shape and safe test invocation.

## Limitations
Requires PyYAML. Recognizes common Pod and workload-template layouts; custom resources, initContainers, and unusual nesting may need additional policy checks.

## Integration
This package is part of Portfolio B (IDs 1501–3000). Integration remains provisional until Portfolio A's descriptor schema, package manager conventions, and runtime dependencies are validated.
