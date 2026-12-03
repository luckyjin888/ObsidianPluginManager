import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import version_consistency as versions


class VersionConsistencyTests(unittest.TestCase):
    def test_semver_numeric_comparison(self):
        self.assertEqual(versions.compare_versions("1.9.0", "1.10.0"), -1)
        self.assertEqual(versions.compare_versions("1.10.0", "1.10.0"), 0)
        self.assertEqual(versions.compare_versions("1.11.0", "1.10.0"), 1)

    def test_semver_stable_is_newer_than_prerelease(self):
        self.assertEqual(versions.compare_versions("1.2.3-beta.2", "1.2.3"), -1)
        self.assertEqual(versions.compare_versions("1.2.3", "1.2.3-beta.2"), 1)
        self.assertEqual(versions.compare_versions("1.2.3-beta.2", "1.2.3-beta.10"), -1)

    def test_non_semver_is_unknown_not_equal(self):
        self.assertIsNone(versions.compare_versions("2026.12", "1.2.3"))

    def test_extracts_latest_public_desktop_not_catalyst(self):
        page = "<h2>1.16.0 Desktop</h2><p>catalyst</p><h2>1.15.1 Desktop</h2><p>public</p><h2>1.15.1 Mobile</h2><p>public</p>"
        self.assertEqual(versions.extract_latest_stable_desktop_version(page), "1.15.1")

    def test_github_release_redirect_extracts_stable_tag_without_body(self):
        response = Mock()
        response.geturl.return_value = "https://github.com/owner/sample/releases/tag/v1.2.3"
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        with unittest.mock.patch.object(versions.urllib.request, "urlopen", return_value=response):
            self.assertEqual(versions.fetch_latest_plugin_release_version("owner/sample"), "1.2.3")

    def test_missing_stable_release_is_error(self):
        with self.assertRaises(ValueError):
            versions.extract_latest_stable_desktop_version("<p>1.16.0 Desktop catalyst</p>")

    def test_inspects_installed_plugins_against_official_registry_repo(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp)
            plugin = vault / ".obsidian" / "plugins" / "sample-plugin"
            plugin.mkdir(parents=True)
            (plugin / "manifest.json").write_text(json.dumps({"id": "sample-plugin", "version": "1.0.0"}), encoding="utf-8")
            registry = {"sample-plugin": {"id": "sample-plugin", "name": "Sample", "repo": "owner/sample"}}
            result = versions.inspect_installed_plugins(vault, registry_loader=lambda: registry, release_lookup=lambda repo: "1.2.0")
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["repository"], "owner/sample")
            self.assertEqual(result[0]["status"], "update_available")

    def test_current_plugin_is_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp)
            plugin = vault / ".obsidian" / "plugins" / "sample-plugin"
            plugin.mkdir(parents=True)
            (plugin / "manifest.json").write_text(json.dumps({"id": "sample-plugin", "version": "1.2.0"}), encoding="utf-8")
            result = versions.inspect_installed_plugins(vault, registry_loader=lambda: {"sample-plugin": {"name": "Sample", "repo": "owner/sample"}}, release_lookup=lambda repo: "v1.2.0")
            self.assertEqual(result[0]["status"], "current")

    def test_unknown_plugin_source_is_not_reported_as_current(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp)
            plugin = vault / ".obsidian" / "plugins" / "manual-plugin"
            plugin.mkdir(parents=True)
            (plugin / "manifest.json").write_text(json.dumps({"id": "manual-plugin", "version": "1.0.0"}), encoding="utf-8")
            result = versions.inspect_installed_plugins(vault, registry_loader=lambda: {}, release_lookup=Mock())
            self.assertEqual(result[0]["status"], "unknown")
            self.assertFalse(result[0].get("latest_version"))

    def test_symlinked_plugin_folder_is_skipped(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp)
            plugins = vault / ".obsidian" / "plugins"
            plugins.mkdir(parents=True)
            outside = vault / "outside"
            outside.mkdir()
            (outside / "manifest.json").write_text(json.dumps({"id": "linked-plugin", "version": "1.0.0"}), encoding="utf-8")
            (plugins / "linked-plugin").symlink_to(outside, target_is_directory=True)
            result = versions.inspect_installed_plugins(vault, registry_loader=lambda: {"linked-plugin": {"repo": "owner/repo"}}, release_lookup=lambda repo: "1.1.0")
            self.assertEqual(result, [])

    def test_report_and_output_use_consistent_status(self):
        report = versions.build_version_report("1.13.7", "1.15.1", [])
        self.assertEqual(report["app"]["status"], "update_available")
        output = []
        versions.print_version_report(report, output.append)
        self.assertTrue(any("需要更新" in line for line in output))
        self.assertTrue(any("检查更新" in line for line in output))


if __name__ == "__main__":
    unittest.main()
