# Installation, replacement and recovery

[Study overview](../README.md) · [Ordered steps](../data/deployment.csv) · [Performance](BENCHMARK.md) · [Security](SECURITY.md)

## Current state

**Argus 0.9.1 is installed, and Ctrl + Shift + Esc opens it.** Replacement was enabled twice and worked, then was reverted when the installed build held more GPU memory than the study allows. After software rendering brought it within the limits, the operator enabled replacement a third time. A final 305-second run with replacement on passed.

| Component | State |
|---|---|
| Argus application | Installed, matches the verified portable file |
| ArgusPrivileged service | Running, automatic start, LocalSystem |
| PawnIO driver | 2.2.0, unchanged by the installation |
| Task Manager replacement | On. Both registry views point to the official launcher |
| History, close to tray | On |
| Hardware acceleration | Off, changed by this study |
| Kernel sensors, update checks | On, chosen by the operator |
| AI access, global shortcut, update notices | Off |
| Start at sign-in, AI client integration | Not configured |

## What was tested

| Check | Result | Evidence and limits |
|---|---|---|
| Original entry | Observed | Both registry views had no `taskmgr.exe` key. The native program opened. |
| Official installer | Success, exit code 0 | It refreshed the existing service. Application and service digests matched the portable file. |
| Replacement | Worked three times | The official setting wrote the same launcher command to both registry views. |
| Shortcut | Worked | The operator pressed Ctrl + Shift + Esc. The launcher ran and the hidden Argus window came back. After the third activation the operator confirmed that the shortcut opened Argus. The observer saw the window return and no native Task Manager, but its sampling missed the short-lived launcher that time. |
| Fallback | **One failure path only** | With the recovery record briefly unreadable, the launcher opened Windows Task Manager and logged the error. The lock was then released and the file was unchanged. |
| Recovery | Worked twice, exit code 0 | The official recovery tool removed the redirect. Native Task Manager opened after the first recovery. |
| Uninstall | **Not tested** | No claim is made about what it leaves behind. |

Three earlier fallback attempts did not produce a valid test. Two could not lock a file that was in use, and one had no clear outcome. They are listed in the data and are not counted as passes. A missing or damaged launcher was not simulated. In that case the built-in fallback may never start.

Win + R, the taskbar menu and Ctrl + Alt + Del were not each confirmed separately. They are expected to follow the same redirect, because it applies to every start of `taskmgr.exe`.

## Why replacement was reverted earlier

After the window had been opened and closed to the tray, the interface kept about 233 MiB of dedicated GPU memory. The acceptance rule was no clearly unnecessary GPU memory. Following the operator's standing instruction, the native entry was restored first and the cause was examined afterwards.

The portable tests had started hidden and never drew a window, so they could not show this. The difference comes from the usage sequence and rendering mode. There is no evidence that installation itself caused it. [Measurements](BENCHMARK.md).

## Recovery steps

Try these in order and stop once Ctrl + Shift + Esc opens Windows Task Manager.

1. In Argus, open **Settings → Permissions** and choose **Restore Windows Task Manager**.
2. If the interface does not work, press Win + R and open the `Argus Privileged` folder under Program Files. Run `argus-taskmgr-recover.exe` and approve the Windows prompt. It does not need the interface or the service.
3. If that tool is damaged, follow `taskmgr-recovery.txt` in the same folder. Confirm that the `Debugger` value belongs to Argus, then remove only that value. Leave the key and its permissions alone.
4. Test the shortcut again. No restart was needed in this study.

Removing the application, service or driver is a separate decision. PawnIO is shared with other hardware software, so do not remove it as part of recovery. See the [official guide](https://github.com/Ray-lea/Argus/blob/v0.9.1/docs-en/guide/settings/task-manager.md).
