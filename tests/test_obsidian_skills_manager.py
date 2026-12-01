import unittest
from unittest.mock import Mock, patch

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

    def test_commands_use_argument_arrays_no_shell_and_stop_after_failure(self):
        runner = Mock(side_effect=[Mock(returncode=0), Mock(returncode=1)])
        output = Mock()
        ok = manager.run_commands(
            (("tool", "one"), ("tool", "two"), ("tool", "three")),
            runner=runner,
            output=output,
        )
        self.assertFalse(ok)
        self.assertEqual(runner.call_count, 2)
        for call in runner.call_args_list:
            self.assertIsInstance(call.args[0], list)
            self.assertIs(call.kwargs["shell"], False)
            self.assertIs(call.kwargs["check"], False)

    def test_child_process_warning_explains_inherited_environment_and_permissions(self):
        warning = manager.CHILD_PROCESS_WARNING
        self.assertIn("环境变量", warning)
        self.assertIn("API Key/Token", warning)
        self.assertIn("当前用户权限", warning)
        self.assertIn("不等于沙箱", warning)

    def test_install_prints_child_process_warning_before_confirmation(self):
        with patch("obsidian_skills_manager.shutil.which", return_value="/bin/claude"):
            with patch("builtins.input", return_value="NO"):
                with patch("builtins.print") as printed:
                    with patch.object(manager, "run_commands") as run:
                        self.assertEqual(
                            manager.main(["--agent", "claude-code", "--action", "install"]),
                            0,
                        )
                        run.assert_not_called()
                        joined = "\n".join(str(call.args[0]) for call in printed.call_args_list)
                        self.assertIn("环境变量", joined)
                        self.assertIn("不等于沙箱", joined)

    def test_detect_agents_reports_only_executable_presence(self):
        paths = {"claude": "/bin/claude", "codex": "/bin/codex"}
        found = manager.detect_agents(which=lambda name: paths.get(name))
        self.assertEqual(found["claude-code"], "/bin/claude")
        self.assertEqual(found["codex-cli"], "/bin/codex")
        self.assertIsNone(found["npx-skills"])

    def test_manual_chatgpt_entry_is_documented(self):
        self.assertIn("ChatGPT", manager.MANUAL_GUIDANCE["chatgpt"])

    def test_cancel_does_not_run_any_install_command(self):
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
