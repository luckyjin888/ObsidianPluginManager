# V500 Obsidian Distribution — Release Readiness

Last reviewed: 2026-12-03

## Source-of-truth architecture

- The product repository `luckyjin888/V500` remains the only product source of truth.
- Obsidian runtime source stays in `mobile-plugin/`; the desktop Python manager remains in the repository root.
- Root `manifest.json`, `versions.json`, `styles.css`, and GitHub Release assets form the Obsidian Community Plugin distribution surface.
- The repository root exposes `npm run build` for the Community Directory scanner; it builds `mobile-plugin/src/main.ts` and assembles root `main.js`. The generated bundle is ignored by Git and is not committed to the product source.
- The former adapter repository `ConsistentReturns/ObsidianPluginManager-ObsidianPlugin` remains private and is retained as migration/audit history. Its PR #1 is not merged.

## A/B parity review

The PR #1 adapter source was compared with V500's `mobile-plugin/src/`:

- 11 of 13 TypeScript files have identical Git blob hashes.
- The two differing files are `catalog-view.ts` and `shared-policy-view.ts`. They contain path/layout-specific differences because V500 imports the catalogue from `../../shared/`, while the standalone adapter imports from `../shared/`. V500's versions are retained; they are not overwritten by B.
- `main.ts`, install transaction modules, platform detection, release inspection/verification, shared-policy manager/write modules, and the bundled catalogue match.
- B's CI, release automation, manifest validator, runtime API checker, styles, version mapping, and release-readiness documentation have been adapted to V500's directory and root distribution model rather than copied as a second source tree.

## Current feature scope

Implemented in the current adapter source (subject to CI and device verification):

- Obsidian lifecycle entry point and platform detection.
- Searchable bundled plugin catalogue with platform evidence and risk notes.
- Installation eligibility preflight.
- GitHub latest stable release inspection.
- SHA-256 digest and downloaded asset/manifest verification.
- User-confirmed single-plugin staged installation with backups, read-back verification, rollback attempts, and temporary staging cleanup after success.
- Current-Vault desired-plugin policy preview, edit, backup, and restore workflows.

Not implemented in this adapter and must not be advertised as available:

- Complete product-wide ratings, reviews, popularity/reputation, detailed intelligence profiles, and side-by-side comparisons.
- Batch installation UX.
- Enable/disable/uninstall of other plugins.
- Backup/restore of arbitrary third-party plugin settings.
- Cross-device synchronization of plugin binaries, settings, credentials, or enablement state.
- Management of other Vaults.

The generic product capabilities above remain owned by V500. Any missing reusable capability must be implemented in V500's shared core before an Obsidian-specific adapter is added.

## Automated CI evidence

For PR #25 head commit `2419e0aba7a7ee30b84a4fa3e2c799d6414cf1c0`, the latest GitHub Actions evidence checked on 2026-12-03 is:

- **Tests** (run [47097133807](https://github.com/luckyjin888/V500/actions/runs/47097133807)): all 12 jobs passed. Obsidian adapter build/package passed on Ubuntu, macOS, and Windows; Python compile/catalogue/manifest/unit-test jobs passed for Python 3.10, 3.11, and 3.12 on Ubuntu, macOS, and Windows.
- **Obsidian Plugin CI** (run [47097133673](https://github.com/luckyjin888/V500/actions/runs/47097133673)): Ubuntu and Windows jobs passed; macOS job was still queued at the time of review. Do not describe this workflow as fully passed until the macOS job completes successfully.
- These are CI runner results. They do not replace physical device tests or prove compatibility with every OS release, architecture, or Obsidian build.

## Platform evidence

Use [the physical device smoke-test checklist](./OBSIDIAN_DEVICE_SMOKE_TEST.md) to record repeatable results on each target platform.

| Platform | CI evidence | Physical Obsidian test | Release claim |
| --- | --- | --- | --- |
| Windows | Build and helper checks passed on windows-latest | Pending | Not verified |
| macOS | Build and helper checks passed on macos-latest | Pending | Not verified |
| iPhone / iOS | No iOS device CI; mobile runtime API checks only | Pending | Not verified |
| iPad / iPadOS | No iPadOS device CI; mobile runtime API checks only | Pending | Not verified |
| Android | No Android device CI; mobile runtime API checks only | Pending | Not verified |

Record device model, OS version, Obsidian version, plugin version, exact test steps, and result before marking any platform verified. The manifest's `isDesktopOnly: false` is not a compatibility certification.

## Version 1.0.0 acceptance gates

Version 1.0.0 must not be tagged merely by changing a version string. All gates below must pass:

1. The latest CI for the exact release candidate commit passes on Windows, macOS, and Ubuntu.
2. Runtime source audit confirms no Node.js/Electron-only runtime dependency.
3. Obsidian community metadata validator passes, the root `npm run build` command succeeds for Community Directory build verification, and release assets are generated reproducibly.
4. Installation transaction tests cover corrupt downloads, digest mismatch, path traversal, interrupted writes, backup failure, rollback failure, and existing user data preservation.
5. Physical smoke tests are completed on Windows, macOS, iPhone, iPad, and Android; unsupported capabilities are explicitly documented. Catalogue entries remain blocked until evidence is reviewed and recorded.
6. Security review confirms all writes stay within the current Vault's allowed plugin path and require explicit user confirmation.
7. README, LICENSE, manifest, versions map, and release notes accurately describe only implemented capabilities.
8. Obsidian Community Directory automated checks pass before submission, including manifest, release assets, source code, and build verification. The display name must not include the Obsidian trademark or the word Plugin.

Until these gates are evidenced, this is a release-candidate foundation, not a completed 1.0.0 and not an approved Community Plugin listing.

## Official release process

1. Update root and adapter version metadata together and update `versions.json`.
2. Run `python tools/validate_obsidian_release.py`.
3. Run the plugin CI and inspect all three desktop runner results.
4. Create a Git tag exactly matching the root manifest version (for example `1.0.0`).
5. The release workflow runs the repository-root build command and publishes `main.js`, `manifest.json`, and `styles.css`.
6. Submit the public V500 repository through the Obsidian Community developer dashboard and resolve all automated review findings.
7. Do not claim approval until Obsidian accepts the listing.

No repository visibility changes, tag pushes, formal releases, PR merges, or Community Directory submissions are performed by this preparation workflow.
