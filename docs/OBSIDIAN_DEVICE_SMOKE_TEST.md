# V500 Obsidian Device Smoke Test

Use a **new, disposable test Vault** on each device. Do not test installation, policy restore, or backup workflows in the user's primary Vault.

## Test package

Use the successful GitHub Actions artifact attached to PR #25:

- Obsidian Plugin CI run: https://github.com/luckyjin888/V500/actions/runs/47093531983
- Cross-platform Tests run: https://github.com/luckyjin888/V500/actions/runs/47093531861

These are temporary test artifacts, not a public release. Confirm the ZIP contains a flat plugin folder with `main.js`, `manifest.json`, and `styles.css` (if present). The plugin folder name must be `cross-platform-manager`.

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
- [ ] Capture any error text and screenshots; do not mark the platform verified if a test fails or is skipped.

## Expected safety behavior

The current bundled catalogue has no platform marked `verified`. Therefore third-party plugin installation should be blocked on every device. This is intentional until platform-specific evidence is reviewed. Do not bypass the gate or manually edit the catalogue to force an install.

The current adapter does not batch-install plugins, enable/disable/uninstall other plugins, back up arbitrary third-party settings, or synchronize plugin binaries/settings across devices.

## Results

| Platform | Device / OS / Obsidian versions | Result | Evidence link / notes |
| --- | --- | --- | --- |
| macOS | Pending | Pending | |
| Windows | Pending | Pending | |
| iPhone / iOS | Pending | Pending | |
| iPad / iPadOS | Pending | Pending | |
| Android | Pending | Pending | |

Only change a platform result to **Pass** after completing the checklist on a physical device and reviewing the evidence. CI runner results alone are not device evidence.
