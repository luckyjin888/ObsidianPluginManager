import json
import tempfile
import unittest
from pathlib import Path
from plugin_intelligence import scan_installed_plugins, build_catalog

class PluginIntelligenceTests(unittest.TestCase):
    def test_manifest_and_enabled_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            folder = vault / '.obsidian' / 'plugins' / 'demo'
            folder.mkdir(parents=True)
            (folder / 'manifest.json').write_text(json.dumps({'id':'demo','name':'Demo','version':'1.0'}), encoding='utf-8')
            (vault / '.obsidian' / 'community-plugins.json').write_text('["demo"]', encoding='utf-8')
            result = scan_installed_plugins(vault)
            self.assertEqual(len(result), 1)
            self.assertTrue(result[0]['installed'])
            self.assertTrue(result[0]['enabled'])

    def test_symlink_plugin_directory_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); vault = root / 'vault'; outside = root / 'outside'
            (vault / '.obsidian' / 'plugins').mkdir(parents=True); outside.mkdir()
            (outside / 'manifest.json').write_text('{"id":"outside"}', encoding='utf-8')
            (vault / '.obsidian' / 'plugins' / 'linked').symlink_to(outside, target_is_directory=True)
            self.assertEqual(scan_installed_plugins(vault), [])

    def test_seed_plugin_is_not_falsely_marked_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_catalog(Path(tmp), enrich=False)
            copilot = next(x for x in report['plugins'] if x['id'] == 'copilot')
            self.assertFalse(copilot['installed'])
            self.assertTrue(report['data_quality']['unknown_is_not_zero'])

if __name__ == '__main__':
    unittest.main()