# Performance and stability

[Study overview](../README.md) · [Reproduction](REPRODUCTION.md) · [Every run, including exclusions](../data/runs.csv) · [All distributions](../figures/statistics.csv)

One laptop, one Argus version. These numbers describe that machine on one day. They are not a general ranking of the two programs.

![Mean CPU, private working set and dedicated GPU memory](../figures/comparison.svg)

## Method

- Windows Performance Data Helper counters were read about once per second by a separate Python process. No Argus reading was used to measure Argus.
- Each short case has three runs of 305 samples after a 15-second warm-up. The long case is one run of 3,610 samples.
- Argus figures add the interface, every child process and, where a case is marked **+**, the ArgusPrivileged service. Task Manager figures cover its own process tree.
- CPU is a percentage of all 32 logical processors. GPU is the busiest single engine. P95 uses the nearest-rank method. 1 MiB is 1,048,576 bytes.
- Missing counter values stay missing. They were never replaced with zero.
- The three runs of a tray case are consecutive segments of one process, except E+, which used two. They are not independent launches. Case order was fixed, not random.

## Results

| Case | CPU mean | CPU P95 | CPU peak | Private WS MiB | Peak | Private bytes MiB | GPU mean | Dedicated GPU MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B Task Manager, visible | 0.432 | 0.637 | 2.096 | 84.58 | 109.25 | 159.97 | 0.0001 | 18.74 |
| C Task Manager, minimized | 0.332 | 0.485 | 1.761 | 77.00 | 81.39 | 164.49 | 0 | 18.69 |
| D Argus visible, two displays, one run | 0.424 | 0.976 | 1.272 | 61.44 | 77.91 | 155.93 | 2.4532 | 38.74 |
| D+ Argus visible, one display | 0.263 | 0.488 | 0.637 | 64.46 | 71.01 | 153.97 | 0.0970 | 57.54 |
| E Argus tray, no service | 0.022 | 0.098 | 0.292 | 28.94 | 43.97 | 113.15 | 0.0001 | 13.63 |
| E+ Argus tray | 0.021 | 0.098 | 0.196 | 29.42 | 51.43 | 120.59 | 0.0001 | 13.05 |
| F+ tray with history | 0.024 | 0.098 | 0.245 | 32.88 | 45.95 | 119.43 | 0.0001 | 13.05 |
| G+ MCP bridge idle | 0.020 | 0.098 | 0.195 | 33.37 | 49.75 | 122.51 | 0.0001 | 13.10 |
| H+ MCP query every 30 s | 0.023 | 0.098 | 0.293 | 31.02 | 46.54 | 121.92 | 0.0001 | 13.10 |
| I+ mixed load, tray and history | 0.030 | 0.147 | 0.409 | 45.48 | 50.41 | 121.06 | 0 | 10.63 |
| J+ tray for one hour | 0.023 | 0.098 | 0.294 | 19.32 | 50.93 | 119.54 | 0.0000 | 16.02 |
| K+ service only, after exit | 0 | 0 | 0 | 1.16 | 2.66 | 3.83 | n/a | n/a |

Case A, with both programs closed, averaged 6.542% whole-system CPU. A security scan and other work ran at the time, so A is not an idle baseline and should not be subtracted from other cases.

### What the comparison supports

- **Visible windows (B, D+).** Argus used less process CPU and private working set, and more dedicated GPU memory. The Task Manager page and refresh rate were not recorded, so the settings may differ.
- **Background (C, E+).** A minimized Task Manager and an Argus tray icon do different work at different refresh rates. The numbers show what each costs in that state. They do not show equal work done more cheaply.
- **History (F+ minus E+).** About +0.003 CPU percentage points and +3.46 MiB private working set. History files reached 26,918 bytes over roughly 16.5 minutes, which includes initial allocation.
- **MCP.** See the [separate assessment](MCP.md).

## Installed build: a problem the portable tests missed

The portable tray runs started hidden and never drew a window. After installation the window was opened, used and then closed to the tray, as a person normally would. In that state the interface kept a large block of dedicated GPU memory.

| Installed build, tray after window use | CPU mean | CPU P95 | Private WS MiB | Private bytes MiB | GPU mean | Dedicated GPU MiB | Handles |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPU rendering (default), one run | 0.022 | 0.098 | 60.56 | 176.51 | 0 | **232.91** | 1,579 |
| Software rendering, run 1 | 0.025 | 0.146 | 93.68 | 136.17 | 0.0146 | 0 | 1,318 |
| Software rendering, run 2 | 0.021 | 0.098 | 74.81 | 135.13 | 0 | 0 | 1,306 |
| Software rendering, run 3 | 0.022 | 0.098 | 16.36 | 133.23 | 0 | 0 | 1,303 |
| **Software rendering, all 915 samples** | **0.023** | **0.098** | **61.62** | **134.84** | **0.0049** | **0** | **1,309** |
| Software rendering, replacement on, one run | 0.022 | 0.098 | 65.83 | 149.73 | 0 | 0 | 1,384 |

- **Default rendering failed the GPU memory criterion.** The limit was no clearly unnecessary use. About 233 MiB for a hidden window is a clear excess, and a separate per-process reading attributed it to the interface. CPU and RAM passed.
- **Software rendering passed every background limit.** Private working set peaked at 95.60 MiB, above the 50 MB ideal and below the 150 MB limit. No network endpoint was sampled in these three runs. Process writes averaged about 1.6 KiB/s.
- **The cost is RAM, at least at first.** Private working set was about 93 MiB until it was trimmed during run 2, then about 16 MiB. The mean of 61.62 MiB mixes both states, so read the individual runs. The setting may also use more CPU while the window is visible, which was not measured.
- **With Task Manager replacement on, the result still passed.** Private working set peaked at 68.54 MiB and no network endpoint was sampled. Private bytes were about 16 MiB higher than in the runs before it, after the window had been reopened. Within the run they fell slightly. One run cannot show whether repeated window use adds memory.
- One sample in run 1 shows brief activity, with a CPU peak of 1.17% and a GPU reading of 4.47%. It is included.
- Windows still listed about 26 MiB of committed GPU memory with software rendering, although dedicated and shared use were both zero.

The two modes are not a controlled pair. GPU rendering has one full run in one process, and replacement was turned off after 58 of its 305 samples. Software rendering has three consecutive runs in a new process, with replacement off throughout. The final run reused that process after the window had been reopened and replacement turned on. Kernel sensors and update checks, which the operator enabled, were on in all five runs and off in the portable cases. The GPU-rendering run may not have lasted long enough to show the later trimming. A shorter interrupted run with GPU rendering is in the data and marked excluded.

## One-hour run

![Private bytes, private working set and handles over one hour](../figures/long-run.svg)

| Measure | First 5 min | Last 5 min | Trend across the second half |
|---|---:|---:|---:|
| Private bytes, MiB | 119.82 | 119.57 | −0.06 per hour |
| Private working set, MiB | 38.40 | 16.69 | +0.73 per hour |
| Handles | 1,308.8 | 1,290.4 | −29 per hour |
| Dedicated GPU memory, MiB | 10.63 | 17.06 | 0 per hour |

The working set drops after about ten hidden minutes, which matches the trimming code in `src-gpui/src/memory_pressure.rs` 176–186. Trimming moves pages out of the working set. It does not free private bytes. No sustained growth appeared. **One hour cannot rule out a slow leak**, or one triggered by sleep, page changes or days of use.

An earlier attempt was cut off after 3,370 samples when Task Manager appeared. It is kept in the data as run-46 and excluded here.

## Mixed load

Three pairs of 305-sample phases, in the order off/on, on/off, off/on. The load was 16 low-priority compression threads, 1,600 MiB of touched memory and short CUDA batches. The service was present in both conditions.

| Pair | Compression per s, off → on | Change | CUDA launches per s, off → on | Change |
|---|---:|---:|---:|---:|
| 1 | 17,959 → 17,809 | −0.84% | 348.71 → 350.03 | +0.38% |
| 2 | 16,101 → 18,740 | +16.39% | 339.11 → 348.60 | +2.80% |
| 3 | 15,479 → 17,822 | +15.13% | 323.26 → 334.45 | +3.46% |

Argus did not make the work faster. Other programs and available memory changed between phases, and that variation is larger than any effect of Argus. The result supports one narrow statement: no repeatable slowdown was seen. This was not a model-training benchmark.

**Not completed.** Two calibrations at higher GPU load reached the tool's 81 °C limit with the Argus interface closed, and were stopped. No sustained high-GPU comparison exists.

## Limits that apply to every table

- Ambient work was not controlled. It was sampled and is included in the CSV files.
- Process I/O includes pipes and devices. It is not a measure of SSD writes. System disk and network rates include every other program.
- Desktop Window Manager cost was not attributed. Very short processes can fall between samples.
- The collector itself used about 0.10–0.19% CPU in the short cases. In the mixed load it shared a process with the load generator, so its own cost cannot be separated there.
- Early G and H runs lost counters because of duplicate process names. All six are kept, marked excluded and replaced by repeat runs.
- A true cold start was not measured, because it needs a reboot. Launch and page timings are in [Dynamic behavior](DYNAMIC.md).
