import copy
import json
import unittest

from tools.validate_plugin_catalog import validate_catalog
from obsidian_manager import RECOMMENDED_PLUGINS


class PluginCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pathlib import Path
        cls.catalog = json.loads(
            (Path(__file__).resolve().parents[1] / "shared" / "plugin-catalog.json").read_text(encoding="utf-8")
        )

    def test_catalog_is_valid(self):
        self.assertEqual(validate_catalog(self.catalog), [])

    def test_catalog_has_unique_plugin_ids(self):
        ids = [plugin["id"] for plugin in self.catalog["plugins"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_each_plugin_defines_all_five_platforms(self):
        expected = {"windows", "macos", "ios", "ipados", "android"}
        for plugin in self.catalog["plugins"]:
            self.assertEqual(set(plugin["platforms"]), expected)

    def test_advanced_audio_recorder_is_catalogued_without_claiming_verified_platforms(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "advanced-audio-recorder")
        self.assertEqual(plugin["upstream_url"], "https://github.com/akhmialeuski/advanced-audio-recorder")
        self.assertEqual(plugin["license"], "MIT")
        self.assertTrue(all(record["status"] == "declared_unverified" for record in plugin["platforms"].values()))

    def test_large_language_models_is_catalogued_without_claiming_verified_platforms(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "large-language-models")
        self.assertEqual(plugin["upstream_url"], "https://github.com/eharris128/Obsidian-LLM-Plugin")
        self.assertEqual(plugin["license"], "MIT")
        self.assertTrue(all(record["status"] == "declared_unverified" for record in plugin["platforms"].values()))

    def test_copilot_is_catalogued_with_agpl_license_and_unverified_platforms(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "copilot")
        self.assertEqual(plugin["upstream_url"], "https://github.com/logancyang/obsidian-copilot")
        self.assertEqual(plugin["license"], "AGPL-3.0")
        self.assertTrue(all(record["status"] == "declared_unverified" for record in plugin["platforms"].values()))

    def test_cm_code_editor_is_catalogued_and_available_to_installer(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "cm-code-editor")
        self.assertEqual(plugin["upstream_url"], "https://github.com/gapmiss/cm-code-editor")
        self.assertEqual(plugin["license"], "MIT")
        self.assertTrue(all(record["status"] == "declared_unverified" for record in plugin["platforms"].values()))
        installer_plugin = next(p for p in RECOMMENDED_PLUGINS if p["id"] == "cm-code-editor")
        self.assertEqual(installer_plugin["repo"], "gapmiss/cm-code-editor")

    def test_four_requested_plugins_are_catalogued_with_platform_evidence(self):
        expected = {
            "realclaudian": ("https://github.com/YishenTu/claudian", "MIT"),
            "terminal": ("https://github.com/polyipseity/obsidian-terminal", "AGPL-3.0"),
            "obsidian-languagetool-plugin": ("https://github.com/Clemens-E/obsidian-languagetool-plugin", "AGPL-3.0"),
            "whisper": ("https://github.com/nikdanilov/whisper-obsidian-plugin", "MIT"),
        }
        for plugin_id, (upstream_url, license_name) in expected.items():
            plugin = next(p for p in self.catalog["plugins"] if p["id"] == plugin_id)
            self.assertEqual(plugin["upstream_url"], upstream_url)
            self.assertEqual(plugin["license"], license_name)
            self.assertTrue(all(record["status"] != "verified" for record in plugin["platforms"].values()))
            installer_plugin = next(p for p in RECOMMENDED_PLUGINS if p["id"] == plugin_id)
            self.assertEqual(installer_plugin["repo"], upstream_url.removeprefix("https://github.com/"))


    def test_ytranscript_is_catalogued_and_available_to_installer(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "ytranscript")
        self.assertEqual(plugin["upstream_url"], "https://github.com/lstrzepek/obsidian-yt-transcript")
        self.assertEqual(plugin["license"], "MIT")
        self.assertFalse(plugin["manifest_is_desktop_only"])
        self.assertTrue(all(record["status"] == "declared_unverified" for record in plugin["platforms"].values()))
        installer_plugin = next(p for p in RECOMMENDED_PLUGINS if p["id"] == "ytranscript")
        self.assertEqual(installer_plugin["repo"], "lstrzepek/obsidian-yt-transcript")

    def test_claudian_is_not_declared_mobile_compatible(self):
        plugin = next(p for p in self.catalog["plugins"] if p["id"] == "realclaudian")
        for platform in ("ios", "ipados", "android"):
            self.assertEqual(plugin["platforms"][platform]["status"], "incompatible")


    def test_compatibility_metadata_has_valid_roles_and_overlap_targets(self):
        ids = {plugin["id"] for plugin in self.catalog["plugins"]}
        for plugin in self.catalog["plugins"]:
            self.assertIsInstance(plugin["capabilities"], list)
            self.assertTrue(plugin["recommended_role"])
            self.assertIsInstance(plugin["default_enabled"], bool)
            self.assertTrue(set(plugin["overlap_with"]).issubset(ids))
            self.assertNotIn(plugin["id"], plugin["overlap_with"])

    def test_audio_overlap_is_advisory_and_roles_are_distinct(self):
        recorder = next(p for p in self.catalog["plugins"] if p["id"] == "advanced-audio-recorder")
        whisper = next(p for p in self.catalog["plugins"] if p["id"] == "whisper")
        self.assertIn("whisper", recorder["overlap_with"])
        self.assertIn("advanced-audio-recorder", whisper["overlap_with"])
        self.assertNotEqual(recorder["recommended_role"], whisper["recommended_role"])

    def test_manifest_false_does_not_mark_mobile_as_verified(self):
        for plugin in self.catalog["plugins"]:
            if plugin["manifest_is_desktop_only"] is False:
                for platform in ("ios", "ipados", "android"):
                    self.assertNotEqual(plugin["platforms"][platform]["status"], "verified")

    def test_verified_status_requires_device_evidence(self):
        broken = copy.deepcopy(self.catalog)
        broken["plugins"][0]["platforms"]["ios"] = {
            "status": "verified",
            "evidence": "Claimed verified without device record."
        }
        self.assertTrue(any("verified status requires" in e for e in validate_catalog(broken)))

    def test_duplicate_plugin_ids_are_rejected(self):
        broken = copy.deepcopy(self.catalog)
        broken["plugins"].append(copy.deepcopy(broken["plugins"][0]))
        self.assertTrue(any("duplicate plugin id" in e for e in validate_catalog(broken)))

    def test_unknown_platforms_are_rejected(self):
        broken = copy.deepcopy(self.catalog)
        broken["plugins"][0]["platforms"]["linux"] = {"status": "unknown", "evidence": "test"}
        self.assertTrue(any("must define exactly" in e for e in validate_catalog(broken)))


if __name__ == "__main__":
    unittest.main()
