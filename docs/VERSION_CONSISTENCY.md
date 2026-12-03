# Version consistency check

The manager compares the installed Obsidian desktop version and each installed
official community plugin with the newest public stable release.

## Sources

- Obsidian desktop: the official Obsidian changelog; only entries labelled
  Desktop and public count. Catalyst / early-access releases are excluded.
- Community plugins: the official community-plugins.json directory maps
  installed plugin IDs to upstream GitHub repositories. The latest stable
  GitHub Release is resolved through the public /releases/latest redirect.
  No GitHub API token or subscription credential is used.
- Local versions: installed app metadata and each plugin's local
  .obsidian/plugins/<plugin-id>/manifest.json.

## Result meanings

- Pass: installed version equals latest public stable version.
- Update available: installed version is older than the latest public stable release.
- Local version newer: installed version is newer than the latest public stable
  release; this can be a beta, prerelease or custom build.
- Unknown: source is unavailable, plugin is not in the official directory,
  release tag is not SemVer, or local version cannot be parsed. Unknown is
  never treated as zero or as a pass.

Versions use semantic-version ordering, so 1.10.0 is newer than 1.9.0,
and a stable release is newer than the matching prerelease.

## Updating

The checker is read-only. This is intentional:

- Obsidian desktop updates are applied by Obsidian itself. Use Settings →
  General → Check for updates, then relaunch when Obsidian offers it.
- Community plugin updates are applied by Obsidian's built-in updater. Use
  Settings → Community plugins → Check for updates, then select Update
  all or update individual plugins.

The manager does not replace an application bundle, overwrite plugin files
while Obsidian is running, change plugin settings, or enable newly installed
code. These are security-sensitive operations and the official updater remains
the supported update mechanism.

## Limitations

- Plugins installed from BRAT, manually, or from repositories absent from the
  official community directory are shown as unknown; their source is not guessed.
- GitHub repositories without a public stable Release cannot be compared.
- A version match proves only version equality, not plugin health, compatibility
  or safety.
- Network failures are reported as unknown/error and never as up to date.
