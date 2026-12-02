import importlib.util
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "20y_capture.py"
SPEC = importlib.util.spec_from_file_location("twenty_y_capture", MODULE_PATH)
CAPTURE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CAPTURE)

class TwentyYCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.vault = Path(self.temp.name) / "Vault"
        self.vault.mkdir()
        self.now = datetime(2026, 12, 2, 8, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp.cleanup()

    def test_classifies_youtube_hosts(self):
        self.assertEqual(CAPTURE.classify_url("https://youtu.be/abc"), "youtube")
        self.assertEqual(CAPTURE.classify_url("https://www.youtube.com/watch?v=abc"), "youtube")
        self.assertEqual(CAPTURE.classify_url("https://example.com/article"), "web")

    def test_rejects_non_http_and_type_mismatch(self):
        with self.assertRaises(ValueError):
            CAPTURE.classify_url("file:///etc/passwd")
        with self.assertRaises(ValueError):
            CAPTURE.classify_url("https://youtu.be/abc", "web")

    def test_creates_youtube_note_with_timestamp_sections(self):
        path = CAPTURE.create_capture(self.vault, "https://youtu.be/abc", "测试视频", now=self.now)
        content = path.read_text(encoding="utf-8")
        self.assertIn("capture_type: youtube", content)
        self.assertIn("YTranscript / YouTube Transcript Fetcher", content)
        self.assertIn("重要论据", content)
        self.assertTrue(path.is_relative_to(self.vault.resolve()))

    def test_creates_web_note_and_detects_duplicate(self):
        url = "https://example.com/article"
        path = CAPTURE.create_capture(self.vault, url, "测试文章", now=self.now)
        self.assertIn("Obsidian Web Clipper", path.read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            CAPTURE.create_capture(self.vault, url, "再次采集", now=self.now)

    def test_rejects_path_traversal_and_symlink(self):
        with self.assertRaises(ValueError):
            CAPTURE.create_capture(self.vault, "https://example.com", folder_name="../outside", now=self.now)
        link = self.vault / "linked"
        link.symlink_to(self.vault, target_is_directory=True)
        with self.assertRaises(ValueError):
            CAPTURE.create_capture(self.vault, "https://example.com", folder_name="linked/sub", now=self.now)

    def test_rejects_control_characters_and_normalizes_title(self):
        with self.assertRaises(ValueError):
            CAPTURE.classify_url("https://example.com/" + chr(10) + "Injected: yes")
        path = CAPTURE.create_capture(self.vault, "https://example.com/a", "Title" + chr(10) + "Injected: yes", now=self.now)
        content = path.read_text(encoding="utf-8")
        self.assertIn("# Title Injected: yes", content)
        self.assertNotIn(chr(10) + "Injected:", content.split("---", 2)[1])

    def test_slug_is_filesystem_safe(self):
        self.assertNotIn("/", CAPTURE.safe_slug("../bad:name?"))

if __name__ == "__main__":
    unittest.main()
