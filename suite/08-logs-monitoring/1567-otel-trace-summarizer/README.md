# 1567 — otel-trace-summarizer

**Package:** `otel-trace-summarizer`  
**Version:** `0.1.0`  
**Category:** AI, Machine Learning & AI Productivity

## Purpose
Summarize OpenTelemetry trace JSON span counts, services, durations, and error statuses without sending telemetry anywhere.

## Requirements
Python 3.11+; standard library only.

## Usage
```bash
python -m otel_trace_summarizer --help
```

## Operations and options
Run `--help` for complete syntax, flags, options, exit codes, and examples. Findings are advisory and should be reviewed before operational decisions.

## Examples
```bash
python -m otel_trace_summarizer --help
```

## Attribution
Every help view, including argparse-generated usage/help output, includes the required attribution footer.

## Tests
```bash
python -m unittest discover -s tests -v
```
