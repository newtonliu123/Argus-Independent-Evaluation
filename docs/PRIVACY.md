# Privacy and publication review

[Study overview](../README.md)

This repository was assembled as a separate, clean project. Nothing was copied from the working folder in bulk, and the history of the working folder was never imported.

## What was left out

| Left out | Reason |
|---|---|
| Account names, computer name, local paths, security identifiers | Identify the operator or the machine |
| IP and MAC addresses, adapter identifiers, connection peers | Reveal the network |
| Process names and identifiers, window titles, command lines, history files | Reveal private work |
| FlowControl code, rules, settings and their digests | Private to the operator |
| Raw event logs, registry snapshots, antivirus logs, consent records | Mix study events with unrelated activity |
| Device serial numbers and hardware instance identifiers | Identify specific hardware |
| Exact local timestamps | Replaced with order and elapsed seconds |
| Argus, PawnIO and Flydigi binaries, drivers and source files | Third-party content. Official links are given instead. |

The laptop model, processor, graphics adapters, memory size, Windows build and controller model are published on purpose, because the results depend on them.

## How exports were made

Measurements were exported through an allowlist of named numeric fields. A field that was not on the list could not reach a CSV. Text values are limited to short labels written for this study. Failed, interrupted and excluded runs were exported with the rest.

## Checks before release

1. Every file had to match a fixed list of permitted names. Anything else stopped the release.
2. Text was searched for account names, local paths, identifiers, network addresses, credentials and private configuration.
3. CSV text fields were checked against permitted columns and characters.
4. Files with executable or archive signatures were rejected.
5. [The manifest](../MANIFEST.sha256) records a SHA-256 for each file, and `scripts/check_release.py` verifies it.
6. Staged Git content and commit history were reviewed before the first push.

Pattern searches can miss information they were not written to find. The files were also read by the reviewer, an AI agent working for the operator. If you find something that should not be here, please open an issue without repeating the sensitive value.

## Rights

Argus is licensed by its authors under [AGPL-3.0-or-later](https://github.com/Ray-lea/Argus/blob/v0.9.1/LICENSE). This repository contains no Argus source file or binary. It refers to file paths and line numbers in the public source. Product names belong to their owners, and this study is not affiliated with them.

The study's own reports, data and charts are licensed under [CC BY 4.0](../LICENSE). Its scripts are licensed under the [MIT License](../LICENSE-MIT). Neither license covers Argus, other third-party software, or product names.
