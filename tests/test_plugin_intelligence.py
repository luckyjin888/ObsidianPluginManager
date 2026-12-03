import json
import tempfile
import unittest
from pathlib import Path
from plugin_intelligence import scan_installed_plugins, build_catalog, classify, matching_categories, relation_records, compare_same_category


class PluginIntelligenceTests(unittest.TestCase):
    def test_manifest_and_enabled_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            folder = vault / ".obsidian" / "plugins" / "demo"
            folder.mkdir(parents=True)
            (folder / "manifest.json").write_text(json.dumps({"id": "demo", "name": "Demo", "version": "1.0"}), encoding="utf-8")
            (vault / ".obsidian" / "community-plugins.json").write_text('["demo"]', encoding="utf-8")
            result = scan_installed_plugins(vault)
            self.assertEqual(len(result), 1)
            self.assertTrue(result[0]["installed"])
            self.assertTrue(result[0]["enabled"])

    def test_invalid_enabled_file_keeps_state_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            folder = vault / ".obsidian" / "plugins" / "demo"
            folder.mkdir(parents=True)
            (folder / "manifest.json").write_text('{"id":"demo"}', encoding="utf-8")
            (vault / ".obsidian" / "community-plugins.json").write_text('{"not":"a list"}', encoding="utf-8")
            result = scan_installed_plugins(vault)
            self.assertIsNone(result[0]["enabled"])
            self.assertFalse(result[0]["status_known"])

    def test_symlink_plugin_directory_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault, outside = root / "vault", root / "outside"
            (vault / ".obsidian" / "plugins").mkdir(parents=True)
            outside.mkdir()
            (outside / "manifest.json").write_text('{"id":"outside"}', encoding="utf-8")
            (vault / ".obsidian" / "plugins" / "linked").symlink_to(outside, target_is_directory=True)
            self.assertEqual(scan_installed_plugins(vault), [])

    def test_seed_catalog_is_not_duplicated_and_unknown_is_not_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_catalog(Path(tmp), enrich=False)
            self.assertTrue(report["data_quality"]["unknown_is_not_zero"])
            self.assertTrue(any(x["id"] == "copilot" for x in report["plugins"]))
            self.assertFalse(next(x for x in report["plugins"] if x["id"] == "copilot")["installed"])

    def test_same_category_comparison_shows_unique_capabilities(self):
        rows = [
            {"id": "quickadd", "name": "QuickAdd", "category": "automation", "capabilities": ["capture", "automation"], "recommended_role": "Capture"},
            {"id": "templater", "name": "Templater", "category": "automation", "capabilities": ["templates", "automation"], "recommended_role": "Templates"},
        ]
        comparison = compare_same_category(rows)[0]
        self.assertEqual(comparison["shared_capabilities"], ["automation"])
        self.assertEqual(comparison["unique_capabilities"]["quickadd"], ["capture"])
        self.assertEqual(comparison["unique_capabilities"]["templater"], ["templates"])
        self.assertEqual(comparison["conflict"], "not-established")

    def test_every_reviewed_catalog_capability_has_a_category(self):
        from plugin_intelligence import load_reviewed_catalog
        from pathlib import Path
        catalog = load_reviewed_catalog(Path(__file__).resolve().parents[1] / "shared" / "plugin-catalog.json")
        for plugin in catalog:
            for capability in plugin.get("capabilities", []):
                with self.subTest(plugin=plugin["id"], capability=capability):
                    self.assertTrue(matching_categories([capability]), f"Unmapped capability: {capability}")

    def test_classification_and_overlap_are_not_conflicts(self):
        self.assertEqual(classify(["llm-chat", "ai-agent"])[0], "ai-assistant")
        self.assertIn("capture", matching_categories(["capture", "automation"]))
        self.assertIn("automation", matching_categories(["capture", "automation"]))
        self.assertIn("developer-tools", matching_categories(["terminal", "shell-execution"]))
        self.assertIn("capture", matching_categories(["transcript-search"]))
        self.assertIn("code", matching_categories(["markdown-formatting"]))
        records = [
            {"id": "a", "name": "A", "capabilities": ["chat"], "overlap_with": ["b"], "recommended_role": "A"},
            {"id": "b", "name": "B", "capabilities": ["chat"], "overlap_with": ["a"], "recommended_role": "B"},
        ]
        relation = relation_records(records)[0]
        self.assertEqual(relation["relation"], "partial-overlap")
        self.assertEqual(relation["conflict"], "not-established")


if __name__ == "__main__":
    unittest.main()
