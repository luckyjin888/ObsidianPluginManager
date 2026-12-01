import unittest

from plugin_compatibility import analyze_plugin_compatibility


class PluginCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.plugins = [
            {"id": "recorder", "name": "Audio Recorder",
             "capabilities": ["audio-recording", "speech-to-text"],
             "overlap_with": ["whisper"], "recommended_role": "主要录音入口"},
            {"id": "whisper", "name": "Whisper",
             "capabilities": ["audio-recording", "speech-to-text"],
             "overlap_with": ["recorder"], "recommended_role": "备选转写入口"},
            {"id": "tasks", "name": "Tasks", "capabilities": ["task-management"],
             "overlap_with": [], "recommended_role": "任务管理"},
        ]

    def test_overlap_is_advisory_not_blocking(self):
        notices = analyze_plugin_compatibility(self.plugins, {"recorder", "whisper"})
        self.assertEqual(len(notices), 1)
        self.assertFalse(notices[0]["blocking"])
        self.assertEqual(notices[0]["severity"], "functional_overlap")

    def test_unrelated_plugins_have_no_notice(self):
        self.assertEqual(analyze_plugin_compatibility(self.plugins, {"recorder", "tasks"}), [])

    def test_empty_selection_analyzes_catalog(self):
        self.assertEqual(len(analyze_plugin_compatibility(self.plugins)), 1)


if __name__ == "__main__":
    unittest.main()
