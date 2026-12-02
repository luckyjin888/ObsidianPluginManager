import json
import tempfile
import unittest
from pathlib import Path

from plugin_install_transaction import backup_vault_state, restore_vault_state


class PluginInstallTransactionTests(unittest.TestCase):
    def test_backup_and_restore_plugin_and_enabled_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            vault = root / "Vault"
            plugin = vault / ".obsidian" / "plugins" / "terminal"
            plugin.mkdir(parents=True)
            (plugin / "manifest.json").write_text(json.dumps({"id": "terminal"}), encoding="utf-8")
            enabled = vault / ".obsidian" / "community-plugins.json"
            enabled.write_text('["terminal"]', encoding="utf-8")
            backup = backup_vault_state(vault, ["terminal"])
            (plugin / "manifest.json").write_text("corrupt", encoding="utf-8")
            enabled.write_text("[]", encoding="utf-8")
            restore_vault_state(vault, backup)
            self.assertEqual(json.loads((plugin / "manifest.json").read_text()), {"id": "terminal"})
            self.assertEqual(json.loads(enabled.read_text()), ["terminal"])


    def test_rollback_removes_plugin_that_did_not_exist_before_install(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp) / "Vault"
            plugins = vault / ".obsidian" / "plugins"
            plugins.mkdir(parents=True)
            backup = backup_vault_state(vault, ["terminal"])
            created = plugins / "terminal"
            created.mkdir()
            (created / "manifest.json").write_text('{"id":"terminal"}', encoding="utf-8")
            enabled = vault / ".obsidian" / "community-plugins.json"
            enabled.write_text('["terminal"]', encoding="utf-8")
            restore_vault_state(vault, backup)
            self.assertFalse(created.exists())
            self.assertFalse(enabled.exists())

    def test_restore_rejects_symlinked_obsidian_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            vault = root / "Vault"
            (vault / ".obsidian" / "plugins").mkdir(parents=True)
            backup = backup_vault_state(vault, ["terminal"])
            outside = root / "outside"
            outside.mkdir()
            (vault / ".obsidian").rename(vault / ".obsidian-original")
            try:
                (vault / ".obsidian").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("当前 CI runner 不允许创建符号链接")
            with self.assertRaises(ValueError):
                restore_vault_state(vault, backup)
            self.assertFalse((outside / "community-plugins.json").exists())

    def test_backup_rejects_symlinked_plugin_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            vault = root / "Vault"
            plugins = vault / ".obsidian" / "plugins"
            plugins.mkdir(parents=True)
            outside = root / "outside"
            outside.mkdir()
            try:
                (plugins / "terminal").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("当前 CI runner 不允许创建符号链接")
            with self.assertRaises(ValueError):
                backup_vault_state(vault, ["terminal"])


if __name__ == "__main__":
    unittest.main()
