# Dynamic behavior and connections

[Security evidence](SECURITY.md) · [Deployment](DEPLOYMENT.md) · [Sanitized event sequence](../data/dynamic.csv)

## What was observed

Testing used a primary Windows laptop, ordinary user rights and isolated test profiles. Profiles separate settings and history. They are not a VM or security boundary. The operator handled Windows approvals. The production executable was used without test fixtures for resource samples. UI layout and file-lock controls used a separate built-in test mode.

The observer sampled process trees, TCP and UDP ownership, window state, elevation, history sizes and selected registry snapshots. It compared service, driver, startup and scheduled-task state before and after. Polling was faster near launch and slower thereafter. The data release strips addresses, process identifiers, filenames, registry contents and local timestamps. Entry counts do not measure bytes sent.

| Condition | Observation | Interpretation and limit |
|---|---|---|
| Earlier protection alert | A PowerShell child triggered a McAfee Real Protect memory detection, one detection and zero quarantines. The event predated the successful Portable launch. | No evidence identifying the Argus executable as the target. The underlying script content and false-positive status remain unresolved. |
| Portable launch | Two canceled launch attempts preceded operator approval through SmartScreen. The file digest stayed constant. | Unknown publisher and reputation warning. No protection was disabled. |
| Normal pinned runs | No unexplained outbound endpoint was captured in the accepted runs. | Update checks were disabled. No claim of zero traffic. |
| Operator-enabled service and driver setup | Windows recorded service installation. A helper contacted GitHub and its release-assets host over HTTPS, and a Microsoft host over HTTP. Certificate revocation cache entries changed at about the same time. | Consistent with a driver download and Windows signature checks. Attribution uses timing and cached records, without HTTP bodies. No claim that traffic was telemetry or that every request was accounted for. |
| Exit | The UI and temporary bridges exited in controlled runs. The service stayed running and the shared driver remained registered. | Closing the interface does not remove system components. |
| Production installation | The official installer refreshed the existing service, with a new process. The application, service and UI copy matched the verified Portable. | Tested separately from Portable. No further driver installation was requested. |

Source review found GitHub and project update hosts, configurable third-party proxy routes and user-opened community links. These can reveal the requester and version to a remote party. No automatic upload of process inventories or dedicated behavioral analytics was identified within the reviewed paths. The work did not capture every DNS request, packet, delegated connection, file read, registry write or transient process. Security events, TCP snapshots and on-disk data are complementary, with blind spots.

## Functional cross-checks

- Five near-simultaneous system snapshots yielded four usable CPU comparisons, with absolute differences around 0.1–2.6 percentage points. Available memory differed by roughly 5–47 MiB. The first CPU sample lacked a baseline.
- [Four NVIDIA comparisons](../data/gpu-crosscheck.csv) reported 10–11% and 1,061 of 8,151 MiB via nvidia-smi versus 14.6–16% and 1,074.8 of 7,898 MiB in the corresponding Argus adapter. The total differs by 253 MiB. Different sampling windows, D3DKMT engine selection and residency definitions matter. See `crates/argus-core/src/hardware/gpu.rs` 517–539 and 1007. No reference instrument was established for every GPU field.
- A test parent and bridge child agreed on their relationship. Per-process network data became available with the service, even while local ETW access remained denied. Individual flow accounting was not exhaustively reconciled.
- Two visible launches took about 0.51 and 0.67 seconds from shell return to window detection. A [layout probe](../data/layout.csv) reported process rows after 871 ms. Twelve page transitions had median 55.62 ms, range 54.30–56.84 ms. The 50 ms poll interval and test-mode message processing limit timing precision. Neither cold-cache latency nor click-to-paint time was established.
- For a disposable file, Restart Manager reported 0, 1, 0, 1 holders across open, held, released and held again. All four [Argus dialogs](../data/file-lock.csv) settled without an error, with 67, 73, 67, 73 text items. The holder identity in Argus could not be recovered directly. This is a partial check. No external process was terminated or unlocked.
