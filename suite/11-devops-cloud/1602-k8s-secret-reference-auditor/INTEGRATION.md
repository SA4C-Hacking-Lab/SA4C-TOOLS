# Integration contract: k8s-secret-reference-auditor

Package ID: 1602. Entry point: `k8s_secret_reference_auditor.py`. Python 3.10+; standard-library only. Invoke as a subprocess from the SA4C package runner. Inputs are local files. JSON output is available with `--json` where applicable. The tool performs read-only analysis, does not access network services, and does not modify source inputs. Exit code 0 indicates successful analysis; non-zero may indicate findings or invalid input.
