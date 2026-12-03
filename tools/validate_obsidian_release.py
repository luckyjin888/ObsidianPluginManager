#!/usr/bin/env python3
"""Validate root-level metadata required for an Obsidian Community Plugin release."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
PLUGIN_ID = re.compile(r"^[a-z]+(?:-[a-z]+)*$")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-tag", help="Require the Git tag to exactly match manifest.version")
    args = parser.parse_args()

    try:
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
        adapter_manifest = json.loads((ROOT / "mobile-plugin" / "manifest.json").read_text(encoding="utf-8"))
        package = json.loads((ROOT / "mobile-plugin" / "package.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read release metadata: {exc}")

    required = ("id", "name", "version", "minAppVersion", "description", "author", "isDesktopOnly")
    missing = [key for key in required if key not in manifest]
    if missing:
        fail("root manifest missing fields: " + ", ".join(missing))

    if not isinstance(manifest["id"], str) or not PLUGIN_ID.fullmatch(manifest["id"]):
        fail("manifest id must use lowercase letters and single hyphen separators")
    if "obsidian" in manifest["id"] or manifest["id"].endswith("plugin"):
        fail("manifest id violates Obsidian naming restrictions")
    if (
        not isinstance(manifest["name"], str)
        or not manifest["name"].strip()
        or "plugin" in manifest["name"].lower()
        or "obsidian" in manifest["name"].lower()
        or not re.fullmatch(r"[A-Za-z0-9 +()\\-]+", manifest["name"])
    ):
        fail("manifest name must use allowed basic characters and must not contain 'Obsidian' or 'Plugin'")
    for field in ("version", "minAppVersion"):
        if not isinstance(manifest[field], str) or not SEMVER.fullmatch(manifest[field]):
            fail(f"{field} must use x.y.z semantic version format")
    description = manifest["description"]
    if not isinstance(description, str) or len(description) > 250 or not description.endswith("."):
        fail("description must be at most 250 characters and end with a period")
    if not isinstance(manifest["author"], str) or not manifest["author"].strip():
        fail("manifest author must be a non-empty string")
    if not isinstance(manifest["isDesktopOnly"], bool):
        fail("isDesktopOnly must be boolean")
    if versions.get(manifest["version"]) != manifest["minAppVersion"]:
        fail("versions.json must map the current version to minAppVersion")
    if adapter_manifest.get("id") != manifest["id"]:
        fail("root and mobile-plugin manifest IDs differ")
    if adapter_manifest.get("version") != manifest["version"]:
        fail("root and mobile-plugin manifest versions differ")
    if package.get("name") != manifest["id"]:
        fail("mobile-plugin/package.json name differs from manifest ID")
    if package.get("version") != manifest["version"]:
        fail("mobile-plugin/package.json version differs from manifest version")
    for path in ("README.md", "LICENSE", "styles.css"):
        if not (ROOT / path).is_file():
            fail(f"required repository file is missing: {path}")
    if args.check_tag and args.check_tag != manifest["version"]:
        fail(f"Git tag {args.check_tag!r} does not match manifest version {manifest['version']!r}")

    print(f"Obsidian release metadata valid: {manifest['id']} {manifest['version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
