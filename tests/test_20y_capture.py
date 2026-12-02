import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from tools.20y_capture import classify_url, create_capture, find_duplicate, safe_slug


class TwentyYCaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.vault = Path(self.temp.name) / "Vault"
        self.vault.mkdir()
        self.now = datetime(2026, 12, 2, 8, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp.cleanup()

    def test_classifies_youtube_hosts(self):
        self.assertEqual(classify_url("https://youtu.be/abc"), "youtube")
        self.assertEqual(classify_url("https://www.youtube.com/watch?v=abc"), "youtube")
        self.assertEqual(classify_url("https://example.com/article"), "web")

    def test_rejects_non_http_and_type_mismatch(self):
        with self.assertRaises(ValueError):
            classify_url("file:///etc/passwd")
        with self.assertRaises(ValueError):
            classify_url("https://youtu.be/abc", "web")

    def test_creates_youtube_note_with_timestamp_sections(self):
        path = create_capture(self.vault, "https://youtu.be/abc", "测试视频", now=self.now)
        content = path.read_text(encoding="utf-8")
        self.assertIn("capture_type: youtube", content)
        self.assertIn("YTranscript / YouTube Transcript Fetcher", content)
        self.assertIn("重要论据", content)
        self.assertTrue(path.is_relative_to(self.vault))

    def test_creates_web_note_and_detects_duplicate(self):
        url = "https://example.com/article"
        path = create_capture(self.vault, url, "测试文章", now=self.now)
        self.assertIn("Obsidian Web Clipper", path.read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            create_capture(self.vault, url, "再次采集", now=self.now)

    def test_rejects_path_traversal_and_symlink(self):
        with self.assertRaises(ValueError):
            create_capture(self.vault, "https://example.com", folder_name="../outside", now=self.now)
        link = self.vault / "linked"
        link.symlink_to(self.vault, target_is_directory=True)
        with self.assertRaises(ValueError):
            create_capture(self.vault, "https://example.com", folder_name="linked/sub", now=self.now)

    def test_slug_is_filesystem_safe(self):
        self.assertNotIn("/", safe_slug("../bad:name?"))


if __name__ == "__main__":
    unittest.main()
