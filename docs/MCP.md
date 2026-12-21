# MCP assessment

**Recommendation for this workstation:** leave client integration off. Local aggregate queries can help explain resource spikes. Processes and history can disclose development activity. No model client was configured during the study.

## Source and runtime

The v0.9.1 [automation module](https://github.com/Ray-lea/Argus/tree/v0.9.1/crates/argus-app/src/automation) defines the tool catalog and dispatch in `tools.rs` 50–175 and 214–339, query variants in `protocol.rs` 14–36 and answers in `answers.rs` 94–145. Runtime initialization and listing agreed on ten tools, annotated read-only and non-destructive. The descriptions below are based on the reviewed dispatch. Only overview and study-owned process queries were exercised directly, alongside disabled access and invalid request checks.

| Tool family | Exposure |
|---|---|
| `get_overview` | Hardware, adapters, utilization, battery and potential problem processes |
| `list_processes`, `get_process` | Names, relationships, paths and window data |
| `list_history_metrics`, `get_history_series`, `find_history_events`, `get_history_moment`, `get_history_processes` | Prior activity, resource peaks and process timelines |
| `list_services`, `list_startup_items` | Installed software, service configuration, publishers and startup items |

`src-gpui/src/lib.rs` 196–202, 432–434 and 517, `src-gpui/src/automation.rs` 57–93, 170–212 and 318–366, `crates/argus-app/src/automation/mcp.rs` 44–66 and 110–120, and `crates/argus-service/src/user_pipe.rs` 45–48, 108–119 and 256 show a local stdio bridge using line-delimited JSON-RPC and a session/account-scoped named pipe. No TCP listening port was observed. The inspected path rejects remote pipe clients. Local identity and integrity matter. No independent per-client secret, per-field access control or separate consent for every request was identified.

The test returned a path field, while no command-line field was seen in the checked response. Never infer that credentials in titles, startup strings, paths or other data are safe to share. A remote model provider can receive fields forwarded by a client. Local transport alone does not constrain later processing. Future integration would require separate authorization, minimal tool permissions and filtering before transmission.

No tool for process termination, settings changes, arbitrary shell execution or disconnection was found in the reviewed catalog. This says nothing about the separate privileged service. Read-only calls can still consume memory, query history and update access bookkeeping.

## Incremental cost

[Sanitized RPC observations](../data/mcp.csv) · [All distributions](../figures/statistics.csv)

| Comparison | CPU percentage points | Private WS MiB | Private bytes MiB | Handles |
|---|---:|---:|---:|---:|
| Idle bridge vs tray | −0.00098 | +3.95 | +1.92 | +182.27 |
| Periodic overview vs idle | +0.00261 | −2.35 | −0.59 | −1.80 |
| Periodic overview vs tray | +0.00163 | +1.60 | +1.33 | +180.47 |

Each accepted condition has three 305-second runs. Queries were about 30 seconds apart. Bridge and service are included. Initial counter failures remain in the excluded data. Negative differences can reflect timing and working-set changes. The privacy implications outweigh the measured resource cost on this machine.
