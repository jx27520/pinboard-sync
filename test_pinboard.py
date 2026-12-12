import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import pinboard

URL = "https://www.pinterest.com/exampleuser/design-inspiration/"


class PinboardTests(unittest.TestCase):
    def test_normalizes_url(self):
        self.assertEqual(pinboard.parse_board(URL + "?share=1#top"),
                         (URL, "exampleuser", "design-inspiration"))

    def test_rejects_invalid_urls(self):
        for url in ("https://pin.it/123", "https://www.pinterest.com/",
                    "https://www.pinterest.com/pin/123/", "https://www.pinterest.com/user/board/section/",
                    "https://pinterest.com.evil.test/user/board/", "https://www.pinterest.com/user/../",
                    "https://www.pinterest.com/user/%2e%2e/", "http://pinterest.com/user/board/"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                pinboard.parse_board(url)

    def test_default_no_cookies_and_paths(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pinboard.Path, "home", return_value=Path(tmp)), patch.object(pinboard.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pinboard.main([URL]), 0)
            args = run.call_args.args[0]
            folder = Path(tmp) / "Desktop/Pinterest Boards/exampleuser/design-inspiration"
            self.assertTrue(folder.is_dir())
            self.assertEqual(args[args.index("-D") + 1], str(folder.resolve()))
            self.assertEqual(args[args.index("--download-archive") + 1], str(folder.resolve() / ".pinboard-archive.sqlite3"))
            self.assertNotIn("--cookies-from-browser", args)

    def test_explicit_chrome_and_existing_archive(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pinboard.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, contextlib.redirect_stdout(io.StringIO()):
            folder = Path(tmp) / "My Board"
            archive = Path(tmp) / "existing.sqlite3"
            archive.write_bytes(b"existing data")
            self.assertEqual(pinboard.main([URL, "--chrome", "--output", str(folder), "--archive", str(archive)]), 0)
            args = run.call_args.args[0]
            self.assertEqual(args[args.index("--cookies-from-browser") + 1], "chrome/pinterest.com")
            self.assertEqual(args[args.index("--download-archive") + 1], str(archive.resolve()))
            self.assertEqual(archive.read_bytes(), b"existing data")

    def test_brew_uses_path_executable(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pinboard.shutil, "which", return_value="/opt/homebrew/bin/gallery-dl"), patch.object(pinboard.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pinboard.main([URL, "--brew", "--output", tmp]), 0)
            self.assertEqual(run.call_args.args[0][0], "/opt/homebrew/bin/gallery-dl")
            self.assertNotIn("--cookies-from-browser", run.call_args.args[0])

    def test_brew_missing_executable(self):
        with patch.object(pinboard.shutil, "which", return_value=None), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            pinboard.main([URL, "--brew"])
        self.assertEqual(exc.exception.code, 2)

    def test_failure_propagated(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pinboard.subprocess, "run", return_value=subprocess.CompletedProcess([], 4)), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pinboard.main([URL, "--output", tmp]), 4)

    def test_board_histories_independent(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pinboard.Path, "home", return_value=Path(tmp)), patch.object(pinboard.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, contextlib.redirect_stdout(io.StringIO()):
            pinboard.main([URL])
            pinboard.main([URL.replace("design-inspiration", "travel")])
            paths = [c.args[0][c.args[0].index("--download-archive") + 1] for c in run.call_args_list]
            self.assertNotEqual(*paths)


if __name__ == "__main__":
    unittest.main()
