# Reproduction guide

The public-facing data model is intentionally narrower than a host trace. It preserves individual sample values, observation order, missing counters, exclusions and test-stage outcomes. No original machine profile is needed to recompute the results.

## Offline analysis

Use a clean checkout and Python 3.10 or newer with the standard library. No package installation, Windows access or networking is needed.

```sh
python scripts/analyze.py
python scripts/check_release.py
```

The first command regenerates [distributions](../figures/statistics.csv), [paired throughput](../figures/throughput.csv) and both SVGs. The second verifies the manifest and cross-file invariants. Do this before changing the data. Keep new observations separate from the archival sample.

## Independent Windows measurement

1. On a suitable x64 host check the [official release](https://github.com/Ray-lea/Argus/releases/tag/v0.9.1), version, hash, provenance and antivirus result. Handle any Windows security prompts normally. No service or driver is needed to run the passive sampler. Do not change network policy or interrupt running workloads.
2. Use 64-bit Python and Windows PDH Process V2. Start only the target under test. Set its visible, minimized or tray state yourself. Record display count, GPU selection, refresh rate, AC power, ambient workload and whether the service exists. The collector does not automate applications or set window state.
3. Choose one matching command per run. Never stop an existing service simply to get a baseline. Skip unavailable conditions.

```powershell
python scripts/measure_windows.py baseline --seconds 305
python scripts/measure_windows.py native --seconds 305
python scripts/measure_windows.py argus --seconds 305
python scripts/measure_windows.py argus --seconds 3610
```

The sampler uses a 15 s warm-up, approximately one-second sampling, and writes only numeric rows under the ignored `local-only` directory. It includes Argus-named images and their descendants. Check for unrelated name collisions. The group must stay constant. Native runs require Task Manager with no Argus process. The Argus mode can also measure a service-only state, so verify that the UI exists for UI cases. Repeat each short case three times. Document interruptions. This portable sampler uses V2 for every run. The original study needed V2 specifically for duplicate names in MCP measurements.

4. Compare A (neither), B (native visible), C (native minimized), D (Argus visible), E (tray), F (tray with history), G (idle bridge), H (overview every 30 s), I (mixed workload), J (tray long run) and K (after exit). A suffix + indicates the service was present. F, G and H were separate feature cases. Do not treat J as an hour with every option enabled. `InstalledGPU` and `Installed` are the installed build in the tray after its window was used, with GPU and software rendering. `InstalledReplaced` adds Task Manager replacement.
5. For I, use the [paired workload protocol](BENCHMARK.md) and preserve control order. Replay existing numbers offline if a resource-limited host cannot safely run live loads. Never use a production training job as a disposable stressor. The deliberately stopped high-GPU calibration is not part of the rerun instructions.

   `scripts/mixed_windows.py` runs one phase of about 320 seconds. Without arguments it only prints a notice. With `--run off` or `--run on` it starts the load, so read the code first. It needs AC power, 32 logical processors, an NVIDIA GPU, spare memory and an existing Argus service. It stops at 81 °C, when memory runs low or when the process group changes. It never starts or closes Argus.
6. For input devices use the same physical controller model and standard Windows game controller testing. Check axes, buttons, triggers and reconnect with the device owner. For networking compare the local interface of existing connections before and after. Keep actual peer and routing information private. For MCP use an isolated test profile, local bridge only, and study-owned targets. See [MCP](MCP.md).

## Optional installer signature verification

The independent Node script checks publisher update signatures using Node's cryptographic library. It was developed with Node 24.15.0 and OpenSSL 3.5.5. Place the official installer `Argus_0.9.1_x64-setup.exe`, the matching `latest-v2.json` release feed and the tagged [app.json](https://github.com/Ray-lea/Argus/blob/v0.9.1/resources/app.json) in `local-only`. Run `node scripts/verify-release.mjs`. The verifier reads files and does not execute the installer. The feed must match this version. Independently authenticate the keys if stronger provenance is required.

## Data dictionary

| File | Unit and interpretation |
|---|---|
| [runs.csv](../data/runs.csv) | All benchmark attempts. Anonymous run labels join to measurement rows. Zero-sample attempts stay in the index. |
| [measurements.csv](../data/measurements.csv) | Relative seconds, normalized CPU percentages, bytes for memory, process and system I/O rates in bytes/s, GPU engine percent, counts and collector cost. Private working set is `pws`. `private` is private bytes. Empty means unavailable. |
| [load-runs.csv](../data/load-runs.csv), [load.csv](../data/load.csv) | Mix, pilots, controller state, thermal stops and work completed per interval. `board_gpu` is whole-board busy percent. `gpuBatchSeconds` is cumulative active batch time. Missing board observations between polls are intentional. |
| [dynamic.csv](../data/dynamic.csv) | Ordered portable events, window and elevation flags, endpoint and process counts, registry-change flags, history bytes and exit codes. Distinct run numbering within each auxiliary table. |
| [mcp.csv](../data/mcp.csv) | Allowlisted numeric response summaries and tool categories, with no raw process responses. `ms` denotes request time in milliseconds. |
| [compatibility.csv](../data/compatibility.csv) | Matched and eligible counts per check. Empty means not applicable or not tested. |
| [deployment.csv](../data/deployment.csv) | Installation, replacement, fallback and recovery in order, including attempts that did not produce a valid test. |
| [gpu-crosscheck.csv](../data/gpu-crosscheck.csv) | NVIDIA and first Argus GPU observations, percentages and MiB. |
| [layout.csv](../data/layout.csv), [file-lock.csv](../data/file-lock.csv) | Timing and counts for the separate built-in test-mode checks. |
| [controller.csv](../data/controller.csv) | Five-second aggregate input observations. Axis flags indicate appreciable movement. Distinct button count is cumulative. No event stream or identifiers. |
| [statistics.csv](../figures/statistics.csv) | Counts, means, medians, nearest-rank P95, maximum, minimum and last minus first. Memory expressed in MiB. I/O integrals are estimated from rate times interval. For pooled cases the end difference spans runs and is not a leak estimate. |

All online and deployment procedures require a separate, appropriate environment. This repository contains no installer, elevation helper, driver, routing configuration or registry writer.
