"""Fast watcher tests; no CAD modules or viewer connection required."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import preview


class PreviewWatcherTest(unittest.TestCase):
    def test_rebuilds_after_source_change_and_recovers_from_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "parameters.py"
            source.write_text("headroom=0.6\n")
            calls = []

            def runner(command, check):
                self.assertNotIn("--watch", command)
                self.assertIn("--part", command)
                self.assertIn("base", command)
                self.assertFalse(check)
                calls.append(command)
                if len(calls) == 1:
                    # Simulate an edit during a failed regeneration.
                    source.write_text("headroom=0.8\n# changed\n")
                    return subprocess.CompletedProcess(command, 1)
                raise KeyboardInterrupt

            with patch.object(preview, "CAD_DIR", folder), \
                 patch.object(preview.sys, "argv", ["preview.py", "--part", "base", "--watch"]), \
                 patch.object(preview.time, "sleep"), \
                 patch.object(preview.subprocess, "run", side_effect=runner):
                preview.watch(None)
            self.assertEqual(len(calls), 2)

    def test_ignores_generated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "model.py").write_text("x=1")
            with patch.object(preview, "CAD_DIR", folder):
                before = preview.snapshot()
                (folder / "mesh.stl").write_bytes(b"test")
                self.assertEqual(before, preview.snapshot())
                (folder / "model.py").write_text("x=12345")
                self.assertNotEqual(before, preview.snapshot())


if __name__ == "__main__":
    unittest.main()
