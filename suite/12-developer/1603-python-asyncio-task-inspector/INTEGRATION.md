# Integration contract: python-asyncio-task-inspector

Package ID: 1603. Entry point: `python_asyncio_task_inspector.py`. Python 3.10+; standard-library only. Invoke as a subprocess from the SA4C package runner. Inputs are local files. JSON output is available with `--json` where applicable. The tool performs read-only analysis, does not access network services, and does not modify source inputs. Exit code 0 indicates successful analysis; non-zero may indicate findings or invalid input.
