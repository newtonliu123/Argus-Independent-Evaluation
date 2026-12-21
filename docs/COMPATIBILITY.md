# Compatibility observations

These results describe one laptop and its connected devices. User intervention is recorded separately from observer data.

## FlowControl

The application was launched normally with existing settings. Configuration digests were compared locally before and after observation. The release contains neither these digests nor rules, process lists, adapter identifiers, network addresses or private implementation details. No rule was edited. A local observer matched existing TCP source addresses to interfaces. Traffic was left undisturbed.

| Observation | Result |
|---|---|
| Wired control | 15 of 15 attributable established IPv4 connections on the expected device |
| Mixed-load tray runs | 14 of 14, 16 of 16, then no eligible connection in the third snapshot |
| After exit | 19 of 19 on the expected device |
| Controller session | 9 of 9 at baseline, 8 of 8 with all three applications present |
| Wireless | Disconnected. Some existing TCP connections associated with the unavailable interface were observed on a different interface before Argus started. No dual-link or failover conclusion. |

Counts from different snapshots may overlap. Source address agreement is consistent with the intended path. It cannot distinguish direct routing from the default route. UDP, QUIC, VPN and active link changes were outside this validation. FlowControl was present in 915/915 Argus-on mixed samples and 886/915 controls. It was absent during the earlier hour-long run. The operator confirmed an accidental close in the later controller session. It was relaunched normally, stayed responsive during the active input checks, and did not show a new application failure in the inspected events.

## Flydigi Direwolf 4 and PawnIO

The original registered driver was consistent with the vendor-bundled 2.0.1 image. During earlier interactive testing the operator enabled the privileged service and approved moving to 2.2.0. This change predates the compatibility follow-up. No further driver update, removal or rollback was performed.

- The registered file had a valid signature and version 2.2.0. Two independent service health reads reported 2.2.0 for the active device. The original vendor file still existed. The Flydigi service stayed running.
- The bundled client library passed signature verification. Its library version 2.0.0 is distinct from the kernel driver version. Ordinary access to the device was denied. The first Windows elevation prompt was canceled. On the next authorized attempt, the signed library opened and closed the existing device successfully. No sensor module was loaded by that check. The vendor GUI and service signature checks separately reported certificate time validity errors. No claim of vendor file tampering is made.
- The Windows bus description identified a Direwolf 4, presented through the Xbox-compatible interface. One XInput slot was present. The [three-minute observation](../data/controller.csv) used about 20 ms polling and retained five-second aggregate flags. Both axes of both sticks, both analog triggers and 12 distinct digital button bits registered during the session. The combination of the Argus tray, history, FlowControl and the Flydigi service was observed during active input.
- A gap in input reports was real. The operator confirmed disconnecting and reconnecting the device. Input polling recovered, and the model was identified again. The gap is preserved in the CSV. There was no forced disconnect, simulated input, vibration test or firmware operation.

**Interpretation.** The tested input path and vendor library worked with the current registration. This does not prove that controller input depends on PawnIO, that the driver was necessary for it, or that every vendor feature works. Remapping, firmware updates, haptics, BLE accessories, sensor accuracy and behavior after a reboot remain outside this result.

## Development workload

Two local agent tools were observed throughout the mixed-load on and off samples and the earlier long run. Presence does not validate output quality or training throughput. CPU compression and a bounded CUDA workload served as independent work indicators. No existing workload was terminated or reset. [Performance evidence](BENCHMARK.md).
