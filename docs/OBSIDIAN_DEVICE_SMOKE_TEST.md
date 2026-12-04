# V500 Obsidian Device Smoke Test

Use a disposable test Vault on each device. Do not test installation, policy restore, or backup workflows in the user's primary Vault.

## Test package

The package tested by the user was the V500 Obsidian test distribution (manifest version 0.1.0). CI artifacts are separate from the physical-device test package and do not replace device results.

## Record before testing

For each device, record:

- Device model:
- OS name and exact version:
- Obsidian version:
- V500 test package / manifest version:
- Date:
- Tester:

## Smoke-test checklist

- [ ] Install V500 only in the disposable test Vault using a trusted installation method for that platform.
- [ ] Enable V500 and confirm Obsidian starts without a plugin error.
- [ ] Open the command palette and run **Show current device platform**; confirm the reported platform is plausible.
- [ ] Run **Open plugin compatibility catalogue**; confirm search, risk notes, and all five platform evidence labels render.
- [ ] Select a catalogue entry and run **Check install eligibility**; unverified entries must remain blocked.
- [ ] If network access is available, run **Inspect latest release** for a catalogue entry with an upstream URL. Confirm network failures are shown clearly and do not change Vault files.
- [ ] Run **Preview shared plugin policy (read-only)** and confirm it does not modify files.
- [ ] In the disposable Vault only, use **Manage shared plugin policy** to save a harmless test entry, create/inspect a backup, and restore it. Confirm the preview reflects the restored state.
- [ ] Restart Obsidian and confirm V500 loads and the saved test state remains consistent.
- [ ] Confirm the Vault's notes and unrelated plugin settings were not changed.
- [ ] Capture any error text and screenshots; do not mark catalogue plugins/platforms verified without plugin-specific evidence.

## Expected safety behavior

The current bundled catalogue has no platform marked `verified`. Therefore third-party plugin installation should be blocked on every device. This is intentional until plugin-specific platform evidence is reviewed. Testing that V500 itself runs on a platform does not prove that every catalogue plugin is compatible there. Do not bypass the gate or manually edit the catalogue to force an install.

The current adapter does not batch-install plugins, enable/disable/uninstall other plugins, back up arbitrary third-party settings, or synchronize plugin binaries/settings across devices.

## Results

The project owner reported on 2026-12-04 that V500 testing was completed on all five target platform families. Exact device models, OS/Obsidian versions, test dates, and evidence links were not included in that report and must be added before these rows are treated as independently auditable Pass records.

| Platform | Device / OS / Obsidian versions | Reported status | Evidence link / notes |
| --- | --- | --- | --- |
| macOS | Details pending | Completed per project-owner report (2026-12-04) | Device-level record not yet attached |
| Windows | Details pending | Completed per project-owner report (2026-12-04) | Device-level record not yet attached |
| iPhone / iOS | Details pending | Completed per project-owner report (2026-12-04) | Device-level record not yet attached |
| iPad / iPadOS | Details pending | Completed per project-owner report (2026-12-04) | Device-level record not yet attached |
| Android | Details pending | Completed per project-owner report (2026-12-04) | Device-level record not yet attached |

Do not infer catalogue-plugin compatibility from these V500 adapter smoke-test reports. Keep catalogue evidence at `unknown` / `declared_unverified` until each plugin's compatibility is separately evidenced.
