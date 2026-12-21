import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "feature_numbering.py"
SPEC = importlib.util.spec_from_file_location("feature_numbering", SCRIPT)
numbering = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(numbering)


class FeatureNumberingTests(unittest.TestCase):
    def test_target_keys_escape_git_unsafe_bytes_without_collisions(self):
        self.assertEqual(numbering.target_key("site one"), "site%20one")
        self.assertEqual(numbering.target_key("site%20one"), "site%2520one")
        self.assertEqual(numbering.target_key("site.lock"), "site%2Elock")
        self.assertEqual(numbering.target_key("café"), "caf%C3%A9")
        for target in ("site one", "site%20one", "site.lock", "café"):
            branch = f"multi-sites/{numbering.target_key(target)}/001-example"
            subprocess.run(
                ["git", "check-ref-format", "--branch", branch],
                capture_output=True, check=True,
            )

    def test_numbers_are_scoped_to_target_across_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "001-local").mkdir()
            (root / "009-file").touch()
            refs = [
                "refs/heads/multi-sites/site-a/002-local",
                "refs/remotes/origin/multi-sites/site-a/004-remote",
                "refs/remotes/team/origin/multi-sites/site-a/005-remote",
                "refs/heads/multi-sites/site-b/099-other",
                "refs/remotes/origin/088-legacy",
            ]
            key, numbers = numbering.used_numbers("site-a", root, ["003-tracked"], refs)
            self.assertEqual(key, "site-a")
            self.assertEqual(numbers, ["001", "002", "003", "004", "005"])

    def test_invalid_tracked_id_is_not_silently_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "no three-digit prefix"):
                numbering.used_numbers("site", tmp, ["invalid"], [])

    def test_missing_spec_directory_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            key, numbers = numbering.used_numbers("site", Path(tmp) / "new", [], [])
            self.assertEqual((key, numbers), ("site", []))

    def test_cli_reads_real_git_refs_and_reports_exhausted_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(
                ["git", "-C", str(root), "-c", "user.name=Test", "-c",
                 "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                 "-c", "core.hooksPath=/dev/null",
                 "commit", "--allow-empty", "-q", "-m", "initial"],
                check=True,
            )
            for ref in (
                "refs/heads/multi-sites/site-a/002-example",
                "refs/remotes/origin/multi-sites/site-b/090-other",
            ):
                subprocess.run(["git", "-C", str(root), "update-ref", ref, "HEAD"], check=True)
            command = [
                sys.executable, str(SCRIPT), "--project-root", str(root),
                "--target", "site-a", "--spec-dir", "specs/site-a",
            ]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout)["suggested_number"], "003")
            result = subprocess.run(
                command + ["--tracked-id", "999-existing"],
                capture_output=True, text=True, check=True,
            )
            self.assertIsNone(json.loads(result.stdout)["suggested_number"])


if __name__ == "__main__":
    unittest.main()
