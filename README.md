# Argus 0.9.1: an independent evaluation

**English** · [繁體中文](README.zh-TW.md)

An independent security, performance and compatibility study of [Argus](https://github.com/Ray-lea/Argus), an open-source task manager for Windows. Argus was tested on one working laptop on 21 December 2026 (UTC+8). The study is not affiliated with the Argus authors.

## Conclusion

Argus was light in the background on this machine, and no malicious behavior was found. One real problem appeared after installation: with default rendering, the tray process kept about 233 MiB of GPU memory once its window had been used. Turning off hardware acceleration removed it, at the cost of more RAM.

| Area | Verdict | Basis |
|---|---|---|
| Security and privacy | **CONDITIONAL PASS** | No malicious operation or exploitable defect confirmed. The files have no Windows publisher signature, the build was not reproduced, and the optional service runs with SYSTEM rights. |
| Background resources, default rendering | **FAIL** on GPU memory | About 233 MiB dedicated GPU memory in the tray after the window was used. CPU and RAM were within limits. |
| Background resources, software rendering | **PASS** | Three 305-second runs: mean CPU 0.023%, dedicated GPU memory 0, private working set 61.6 MiB on average and 95.6 MiB at most. One more run with replacement on also passed. |
| Stability | **PASS** within the tested hour | No sustained growth in 3,610 seconds. A slow leak cannot be ruled out. |
| Compatibility | **PASS** for what could be tested | Controller input, the vendor library and wired routing worked. Wireless routing and other vendor features were not tested. |
| Replacing Task Manager | **Works, now on** | Shortcut, one fallback path and recovery worked. It was reverted for the GPU memory finding, then enabled again with software rendering. Uninstall was not tested. |

![Mean CPU, private working set and dedicated GPU memory](figures/comparison.svg)

## Test machine

| Item | Value |
|---|---|
| Laptop | ASUS TUF Gaming A16 FA608PM, 16 GB RAM |
| Processor | AMD Ryzen 9 8940HX, 16 cores, 32 logical processors |
| Graphics | NVIDIA GeForce RTX 5060 Laptop GPU (driver 621.01), AMD Radeon 610M |
| Windows | Windows 11 Home 26H2, build 26300.10248 |
| Argus | v0.9.1 x64, commit `6344fdefdf31cf0af6459530de81d8d256bf0b7c` |

## Acceptance limits

These were set before testing. They are the operator's targets, not promises made by Argus.

| Background measure | Ideal | Limit |
|---|---:|---:|
| Mean CPU, all cores | 0.5% | 1% |
| Private working set | 50 MB | 150 MB |
| Mean GPU | near 0% | 1% |
| Dedicated GPU memory | near zero | no clearly unnecessary use |
| Disk, network | near zero | no sustained writes, every connection explainable |
| Memory and handles | no sign of a leak | no sustained abnormal growth |

## How to read the evidence

| Kind | Where it appears |
|---|---|
| Measured here | Tables and CSV files, including failed, interrupted and excluded runs |
| Inferred | Marked with wording such as "consistent with" or "expected" |
| Claimed by the project | Linked to the official page or source line |
| Not verified | Listed below and in the limits of each report |

## Reports and data

- [Security review](docs/SECURITY.md) and [runtime and network behavior](docs/DYNAMIC.md)
- [Performance, long run and mixed load](docs/BENCHMARK.md)
- [FlowControl, Flydigi and PawnIO](docs/COMPATIBILITY.md)
- [Local AI integration (MCP)](docs/MCP.md)
- [Installation, fallback and recovery](docs/DEPLOYMENT.md)
- [Reproduction and data dictionary](docs/REPRODUCTION.md)
- [Privacy review and rights](docs/PRIVACY.md)
- [All runs](data/runs.csv) and [all samples](data/measurements.csv)

To recompute the tables and charts with Python 3.10 or newer and no extra packages:

```sh
python scripts/analyze.py
python scripts/check_release.py
```

## What remains unknown

- Whether the released files were built only from the public source.
- Slow leaks, or behavior over days, sleep cycles and repeated window use.
- Sustained high GPU load. Two calibration attempts reached a temperature limit with the Argus interface closed.
- Wireless and dual-network routing, UDP, QUIC and VPN traffic.
- Flydigi haptics, firmware updates, remapping and accessories.
- Uninstalling Argus, and most fallback failure modes.
- Any other computer. Results from one laptop should not be generalized.

## Recommendations for this machine

- Keep hardware acceleration off if GPU memory matters. Leave it on if RAM matters more.
- Leave AI access off. Process and history data can reveal private work.
- Install the privileged service only if you want Task Manager replacement or its advanced features. Basic monitoring works without it.
- Get Argus from its [official release page](https://github.com/Ray-lea/Argus/releases/tag/v0.9.1). This repository contains no Argus files.

## Reuse and citation

You may share and adapt the reports, data and charts under [CC BY 4.0](LICENSE), as long as you give credit, link to this repository and say whether you changed anything. The code in `scripts` is under the [MIT License](LICENSE-MIT). Argus itself has its own license, [AGPL-3.0-or-later](https://github.com/Ray-lea/Argus/blob/v0.9.1/LICENSE).

Suggested citation: *Argus 0.9.1: an independent evaluation*, Argus-Independent-Evaluation, December 2026.
