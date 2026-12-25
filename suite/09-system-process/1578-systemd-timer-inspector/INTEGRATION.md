# Integration Contract

- Package ID: `1578`
- Entry module: `systemd_timer_inspector.py`
- Runtime: Python 3.10+ standard library only
- Input: service.timer
- Output: JSON-compatible Python data structures; CLI emits JSON.
- Exit codes: `0` success, `2` invalid input/runtime error.
- No network access is performed.
