# Vault Extension Manager

Vault Extension Manager is the Obsidian Community Plugin distribution of the ObsidianPluginManager product. This repository is the single product source of truth; the TypeScript runtime adapter lives in `mobile-plugin/`.

- Plugin ID: `cross-platform-manager`
- Display name: `Vault Extension Manager`
- Current development version: `0.1.0`
- License: GPL-3.0-only

## Features in this adapter

- Search the bundled plugin catalogue by plugin name or ID.
- Review risk notes and separate Windows, macOS, iOS, iPadOS, and Android compatibility evidence.
- Check installation eligibility against the current runtime and evidence policy.
- Inspect the latest stable GitHub Release of a catalogue entry.
- Download only allowlisted release assets and verify their GitHub-published SHA-256 digests.
- Validate the downloaded manifest, plugin ID, release version, and minimum Obsidian API version.
- Install one selected plugin at a time after explicit user confirmation.
- Stage verified files, back up existing `manifest.json`, `main.js`, and `styles.css`, verify writes, and attempt rollback if a live write fails.
- Remove temporary staging files after a successful install while retaining the verified backup.
- Preview and manage the current Vault's shared desired-plugin policy, including backup and restore workflows.

The installer writes only the selected plugin's allowlisted runtime files under the current Vault's configured `.obsidian/plugins/<plugin-id>/` directory. It does not overwrite `data.json`, arbitrary plugin settings, unknown files, or enablement state. A user may need to enable/reload an installed plugin manually.

## Important limits

- This adapter currently installs **one plugin at a time**; batch installation is not implemented.
- It does not enable, disable, or uninstall third-party plugins.
- It does not back up or restore arbitrary third-party plugin settings or credentials.
- It does not synchronize plugin binaries, settings, credentials, or enablement between devices.
- It manages only the current Vault; it cannot manage other Vaults.
- Product-wide reviews, ratings, popularity, and the full intelligence/comparison features are not all exposed in this adapter.

## Platform compatibility and safety

The manifest sets `isDesktopOnly: false` because the adapter is written against Obsidian's cross-platform APIs. This is **not** a claim that every platform has been physically tested.

Catalogue entries marked `declared_unverified`, `unknown`, or `incompatible` are blocked by the installation policy. The current catalogue has no platform evidence marked `verified`, so installation remains blocked until real device evidence is reviewed and recorded. Do not change entries to `verified` merely to enable installation.

CI on Windows, macOS, and Ubuntu tests build and helper behavior on those runners. It does not prove runtime compatibility in Obsidian on Windows, macOS, iPhone, iPad, or Android. Record device model, OS version, Obsidian version, plugin version, test steps, and results before making platform claims.

## Network and privacy

- The adapter contacts GitHub's public API to inspect a selected repository's latest stable release and downloads only the allowlisted release assets required for a user-requested installation.
- It does not send Vault note contents, API keys, cookies, or private plugin settings to the project.
- It does not include client-side telemetry.
- The current Vault is modified only when the user confirms an installation or explicitly saves/restores the shared plugin policy. Existing allowlisted runtime files are backed up before replacement.

## Build and package

Requires Node.js 20+, npm, and Python 3.

For Community Directory build verification, the repository root exposes a build command:

```sh
npm install
npm run build
```

This builds `mobile-plugin/src/main.ts` and assembles the root `main.js` expected by Obsidian. For adapter development and test packaging:

```sh
cd mobile-plugin
npm install
npm run verify
```

The CI workflow packages a flat ZIP containing `main.js`, `manifest.json`, and `styles.css` when present. The Actions artifact is a test package, not a formal GitHub Release or an approved Community Directory listing.

## Test installation

Use the ZIP artifact from a successful GitHub Actions run for this PR. On mobile, use a trusted ZIP installer that supports your Obsidian platform. If iOS/iPadOS cannot access the downloaded ZIP through the chosen installer, use a trusted desktop-based test route rather than manually modifying hidden vault folders.

## Official release status

This branch is a development candidate, not a published 1.0.0 release and not an approved Community Plugin listing. Follow [the release readiness checklist](../docs/OBSIDIAN_PLUGIN_RELEASE_READINESS.md) before creating a version tag or submitting it to the Community Directory.
