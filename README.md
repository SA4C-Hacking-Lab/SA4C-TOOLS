# SA4C-TOOLS

SA4C's own tools and the tool registry. The Android app (SA4C-TERMINAL) packages the runtime files of `tools/` as assets.

| Path | Purpose |
|---|---|
| `tools/registry/registry.json` | the registry the app reads (declares every tool and its entrypoint) |
| `tools/<category>/` | tool entrypoints: `core`, `developer`, `environment`, `files`, `network`, `packages`, `system`, `utilities` |
| `tools/tests/` | standalone tool tests (`sh tools/tests/run-all-tests.sh`) |
| `tools/src/` | pure Kotlin/JVM registry parser and validator (`./gradlew :tools:test`) |
| `tools/docs/` | integration contract and architecture notes |

## Adding a tool
1. Put the entrypoint in its category folder (for example `tools/files/my-tool.sh`).
2. Add a descriptor and list it in `tools/registry/registry.json` (see `tools/docs/TOOL-DESCRIPTOR.md`).
3. Add `tools/tests/test-my-tool.sh` and call it from `tools/tests/run-all-tests.sh`.
4. Commit to `main`: both test workflows run.

## Getting the tools into the app
In the SA4C-TERMINAL repository run `scripts/sync-tools.sh /path/to/SA4C-TOOLS/tools`, then commit the updated `tools-bundle/`.
