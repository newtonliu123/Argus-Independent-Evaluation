# Security review of the Windows x64 release

[Study overview](../README.md) · [Dynamic evidence](DYNAMIC.md) · [Local AI integration](MCP.md)

**Conditional pass for the tested configuration.** No malicious operation or exploitable product defect was confirmed in this review. Coverage combined release verification, source review and independent Windows observations. It did not include exploit development or an attempt to bypass Windows access checks. The minimum-trust choice for basic monitoring is a non-elevated interface with no additional privileged components. The system-wide Task Manager integration requires more authority.

## Chain of evidence

| Check | Finding from the study snapshot |
|---|---|
| [Release](https://github.com/Ray-lea/Argus/releases/tag/v0.9.1) | v0.9.1, published 2026-12-17 20:01:33 UTC. Latest stable at collection. |
| [Source](https://github.com/Ray-lea/Argus/tree/6344fdefdf31cf0af6459530de81d8d256bf0b7c) | Annotated tag `c57ad3b1022ccf09d1e9466fec676aa329dd0500` resolved to `6344fdefdf31cf0af6459530de81d8d256bf0b7c`. GitHub reported unsigned tag and commit. The archive matched all 2,413 Git blobs after accounting for three line-ending conversions. |
| [Build workflow](https://github.com/Ray-lea/Argus/blob/v0.9.1/.github/workflows/release.yml) | Lines 16–39, 60–125, 197–242 and 278–345 connect tag validation, checks, builds, signing, verification, checksums and release. Principal actions reviewed were pinned to commits. [Run 50138112704](https://github.com/Ray-lea/Argus/actions/runs/50138112704) matched the release commit. Build and signing share workflow trust. |
| [Maintenance](https://github.com/Ray-lea/Argus/graphs/contributors) | Contributor snapshot showed strong concentration, with 1,913 contributions for the lead versus 17 and 13 for the next two. Counts cannot authenticate a maintainer or rule out account compromise. |
| x64 portable SHA-256 | `5a31d747612d70aaa94b4ea3822defb1ca948f0c1aa236446dc56589cd53d541` |
| x64 installer SHA-256 | `8c77e69b1467583408d2921f0a025a4cd51c494456d05f90190c26233b3af918` |
| Distribution integrity | Both matched release checksums. Neither had Windows Authenticode publisher assurance. Installer signatures in the update metadata verified with Minisign and ML-DSA-65 using the source snapshot's public keys. A truncated input failed. Offline NSIS inspection found eight blocks, with an entire executable identical to Portable at decompressed offset 189,620. Installed executable, service and replacement UI later matched the same digest. |
| Remaining uncertainty | The team did not reproduce the build or independently authenticate the maintainer's signing keys out of band. A common compromise of sources, keys and artifacts remains possible. Matching a digest alone establishes byte identity. |

McAfee was the active registered product, Windows Security Center reported good status, and Defender was inactive. The operator reported clean McAfee scans of both study folders. A separate local AMSI pass returned NOT_DETECTED on 2,435 files. This does not establish comprehensive scanning of nested formats. Defender scans had failed. The operator handled SmartScreen and elevation. No security setting was relaxed. See the [event analysis](DYNAMIC.md) for the earlier block and its uncertain cause.

## Dependency and advisory triage

The lockfile contained 899 registry package versions with checksums, 10 local packages and two local GPUI patches in the root manifest. The [OSV batch service](https://google.github.io/osv.dev/post-v1-querybatch/) covered the 899 registry entries and 17 pnpm entries. All eight matches below were maintenance notices. The set includes build dependencies and other targets. Actual linking and reachability in the Windows executable were not established.

| Locked dependency | Advisory | Locked dependency | Advisory |
|---|---|---|---|
| chrono 0.4.45 | [2026-0543](https://osv.dev/vulnerability/RUSTSEC-2026-0543) | instant 0.1.13 | [2024-0384](https://osv.dev/vulnerability/RUSTSEC-2024-0384) |
| paste 1.0.15 | [2024-0436](https://osv.dev/vulnerability/RUSTSEC-2024-0436) | rustls-pemfile 2.2.0 | [2025-0134](https://osv.dev/vulnerability/RUSTSEC-2025-0134) |
| ttf-parser 0.25.1 | [2026-0192](https://osv.dev/vulnerability/RUSTSEC-2026-0192) | zbus_names 4.3.5 | [2026-0371](https://osv.dev/vulnerability/RUSTSEC-2026-0371) |
| zvariant 5.15.1 | [2026-0370](https://osv.dev/vulnerability/RUSTSEC-2026-0370) | zvariant_derive 5.15.1 | [2026-0372](https://osv.dev/vulnerability/RUSTSEC-2026-0372) |

The [repository advisory feed](https://github.com/Ray-lea/Argus/security/advisories) was empty at collection. Three [NVD](https://nvd.nist.gov/vuln/search) keyword searches for PawnIO, Ray-lea Argus and argustask returned zero entries. Aliases, disclosure delays, code outside the lockfiles and later reports limit any inference.

The issue sample contained 537 unique non-PR issues across eight pages. Reports worth following include [malicious support impersonation](https://github.com/Ray-lea/Argus/issues/297), [stuttering](https://github.com/Ray-lea/Argus/issues/722), [storage-related freezes](https://github.com/Ray-lea/Argus/issues/48), [heap growth](https://github.com/Ray-lea/Argus/issues/539), [CUDA accounting](https://github.com/Ray-lea/Argus/issues/543), [GPU power](https://github.com/Ray-lea/Argus/issues/563) and [AI reconnection during updates](https://github.com/Ray-lea/Argus/issues/699). These are third-party reports. No causal claim is made for this machine. Do not run scripts from unsolicited support comments.

## Reviewed behavior and exposure

Paths below are relative to the pinned [source tree](https://github.com/Ray-lea/Argus/tree/6344fdefdf31cf0af6459530de81d8d256bf0b7c).

| Surface | Evidence and practical consequence |
|---|---|
| Process data | `crates/argus-core/src/details.rs` 89, 208–215, `webview.rs` 254–276, `work_units.rs` 394–402 and `crates/argus-app/src/automation/answers.rs` 476–548 cover process arguments, derived work units, parentage and windows. Treat command lines, names and paths as sensitive. |
| Retention | `crates/argus-app/src/settings.rs` 305–343 and `crates/argus-core/src/history/options.rs` 83–106 enable local history, with defaults of 30 days and 2 GiB. Tray mode still records. Adjust scope before handling confidential work. |
| Network and locks | `crates/argus-core/src/connections.rs` 166–248 and 288, `net_process.rs` 587–636 and `filelock.rs` 202–220 cover TCP/UDP enumeration, privileged network actions, ETW and Restart Manager. Local collection can reveal peer relationships. |
| Updates | `src-gpui/src/updater.rs` 43–65, 243–266, 420–438, 1187–1202, 1370, 1561, `update_transport.rs` 79–89 and `update_signature.rs` 44–51, 64–113, 145–151. Default checks begin after a delay when due. Normal interval 24 h, retry 6 h. The installed app can prefetch. HTTPS, version and signature checks are present. Default policy does not require the second signature. Checks were disabled to pin this study. Ongoing use needs a deliberate update process. |
| Persistence | `src-gpui/src/autostart.rs` 17–19, 137–197 and `crates/argus-service/src/admin/task.rs` 130–170 cover user startup and an optional elevated task. The study did not configure either. `packaging/windows/installer-hooks.nsh` 13–48, 59–119 can close stale copies, refresh the service and coordinate recovery during uninstall. |
| Service | Under `crates/argus-service/src`, `install/scm.rs` 91–108, 443–460, `pipe_server.rs` 51, 73–77, 261–266 and `security.rs` 220–230, 260–291 cover installation, local pipe access, account and integrity checks. `protocol.rs` 10–93, 241–299 and `operations.rs` 123–150 include process, service, priority and connection controls. No such destructive actions were exercised. |
| Replacement | `taskmgr/status.rs` 368–385, 432–454 and `taskmgr/entrypoints.rs` 89–208, 364–411, 618–711 require authorization, perform readiness checks and implement native recovery. A missing launcher may prevent fallback. [Validation and recovery](DEPLOYMENT.md). |

**Measured privilege boundary.** The service ran automatically as LocalSystem from a protected directory. Administrators and SYSTEM had full control, ordinary users had read and execute on the files and read on the service registry key. The extra creator-owner grant was inheritance-only. Interactive users lacked service reconfiguration rights in the captured descriptor. The owner matched the logged-in account. A narrow health query returned version 0.9.1, protocol 14 and active driver 2.2.0. No TCP listening port was seen for this service at inspection. An empty required-privileges list does not demonstrate a restricted process token. See [LocalSystem](https://learn.microsoft.com/en-us/windows/win32/services/localsystem-account) and [service security](https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights).

**Judgment.** Other qualifying processes under the same authorized account can share aspects of this trust boundary. That matters on a development machine running untrusted packages or agents. MCP controls do not constrain the independent service. No arbitrary SYSTEM execution was demonstrated. Basic monitoring does not need the service. The official replacement requires it and a separate Windows approval. Avoid extra elevation, drivers and automatic agent access unless their benefits warrant the exposure.

## Kernel driver

[PawnIO Setup 2.2.0](https://github.com/namazso/PawnIO.Setup/releases/tag/2.2.0) matched the pinned installer manifest, size 3,410,960 bytes, SHA-256 `1f519a22e47187f70a1379a48ca604981c4fcf694f4e65b734aaa74a9fba3032` and a valid Windows signature. Nine [module files](https://github.com/namazso/PawnIO.Modules/releases/tag/0.2.12) matched the packaged set. Their internal signatures were not independently verified. In `crates/argus-service/src/driver` see `mod.rs` 77–78, 451–477, 526–555, `package.rs` 46–76, 152–208 and `probe.rs` 209–235, 558–631. The release requires at least 2.2.0 and distinguishes active version from the image on disk. Changing a shared registration affects other hardware software. Basic CPU, memory and available GPU counters work without kernel sensor support. See [physical checks](COMPATIBILITY.md).

## Disclosure

This publication excludes privileged command examples, raw system traces and any material that could expose an unresolved security defect. If a reproducible, unpatched issue emerges, contact the project through its private security channel first and coordinate release of a minimized, redacted report.
