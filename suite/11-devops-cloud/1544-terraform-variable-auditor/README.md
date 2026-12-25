# 1544 — Terraform Variable Auditor

**Package:** `terraform-variable-auditor`  
**Version:** `0.1.0`  
**Category:** Cloud & DevOps Applications

## Purpose
Compare Terraform variable declarations with tfvars assignments and report undeclared or missing variables.

## Requirements
Python 3.10+; standard library only.

## Usage
```bash
python -m terraform_variable_auditor --help
```

## Examples
```bash
python -m terraform_variable_auditor --help
```

## Help
Help provides purpose, available operations, options and examples. All help output ends with the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Scope & Safety
Local, bounded inspection. No exploit execution, credential transmission or remote scanning. Review findings before taking action.
