import unittest
from unittest.mock import Mock

import obsidian_skills_manager as manager


class ObsidianSkillsManagerTests(unittest.TestCase):
    def test_official_claude_install_commands(self):
        self.assertEqual(
            manager.commands_for("claude-code", "install"),
            (
                ("claude", "plugin", "marketplace", "add", "obsidianmd/obsidian-skills"),
                ("claude", "plugin", "install", "obsidian@obsidian-skills"),
            ),
        )

    def test_official_claude_update_command(self):
        self.assertEqual(
            manager.commands_for("claude-code", "update"),
            (("claude", "plugin", "update", "obsidian@obsidian-skills"),),
        )

    def test_codex_only_adds_marketplace_and_documents_gui_step(self):
        self.assertEqual(
            manager.commands_for("codex-cli", "install"),
            (("codex", "plugin", "marketplace", "add", "obsidianmd/obsidian-skills"),),
        )
        self.assertIn("插件目录", manager.AGENTS["codex-cli"].note)

    def test_no_undocumented_update_command_is_invented(self):
        with self.assertRaisesRegex(ValueError, "没有经官方文档确认"):
            manager.commands_for("npx-skills", "update")

    def test_commands_use_argument_arrays_and_stop_after_failure(self):
        runner = Mock(side_effect=[Mock(returncode=0), Mock(returncode=1)])
        output = Mock()
        ok = manager.run_commands(
            (("tool", "one"), ("tool", "two"), ("tool", "three")),
            runner=runner,
            output=output,
        )
        self.assertFalse(ok)
        self.assertEqual(runner.call_count, 2)
        self.assertTrue(all(call.kwargs.get("check") is False for call in runner.call_args_list))

    def test_detect_agents_reports_only_executable_presence(self):
        paths = {"claude": "/bin/claude", "codex": "/bin/codex"}
        found = manager.detect_agents(which=lambda name: paths.get(name))
        self.assertEqual(found["claude-code"], "/bin/claude")
        self.assertEqual(found["codex-cli"], "/bin/codex")
        self.assertIsNone(found["npx-skills"])

    def test_manual_chatgpt_entry_is_documented(self):
        self.assertIn("ChatGPT", manager.MANUAL_GUIDANCE["chatgpt"])

    def test_cancel_does_not_run_any_install_command(self):
        from unittest.mock import patch
        with patch("obsidian_skills_manager.shutil.which", return_value="/bin/claude"):
            with patch("builtins.input", return_value="NO"):
                with patch.object(manager, "run_commands") as run:
                    self.assertEqual(
                        manager.main(["--agent", "claude-code", "--action", "install"]),
                        0,
                    )
                    run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
