import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "config_migration.py"
SPEC = importlib.util.spec_from_file_location("config_migration", SCRIPT)
migration = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(migration)


class ConfigMigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.path = (
            self.project / ".specify" / "extensions" / "multi-sites"
            / "multi-sites-config.yml"
        )
        self.path.parent.mkdir(parents=True)

    def write_config(self, data):
        self.path.write_text(
            yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )

    def test_derives_targeted_dirs_and_removes_legacy_fields(self):
        self.write_config({
            "sites_folder": "docroot/sites",
            "spec_mode": "targeted",
            "planning_mode": "complete",
            "features": [
                {
                    "id": "001-login",
                    "target": "website-alpha",
                    "branch": "001-login",
                    "created": "2026-01-01",
                    "updated": "2026-01-02",
                    "stage": "tasks",
                },
                {"id": "002-core", "target": "core", "stage": "done"},
            ],
        })

        result = migration.migrate_config(self.path)
        data = yaml.safe_load(self.path.read_text(encoding="utf-8"))

        self.assertTrue(result["changed"])
        self.assertEqual(result["migrated"], 2)
        self.assertEqual(
            data["features"][0]["dir"],
            "docroot/sites/website-alpha/specs/001-login",
        )
        self.assertEqual(data["features"][1]["dir"], "specs/002-core")
        self.assertEqual(data["planning_mode"], "complete")
        for entry in data["features"]:
            self.assertFalse(set(entry) & migration.LEGACY_FIELDS)

    def test_derives_single_mode_core_and_site_dirs(self):
        self.write_config({
            "sites_folder": "sites",
            "spec_mode": "single",
            "features": [
                {"id": "001-login", "target": "website-alpha", "stage": "plan"},
                {"id": "002-core", "target": "core", "stage": "specify"},
            ],
        })

        result = migration.migrate_config(self.path)
        data = yaml.safe_load(self.path.read_text(encoding="utf-8"))

        self.assertEqual(result["migrated"], 2)
        self.assertEqual(
            data["features"][0]["dir"], "specs/website-alpha/001-login"
        )
        self.assertEqual(data["features"][1]["dir"], "specs/core/002-core")

    def test_existing_dir_is_authoritative_and_duplicate_dirs_are_rejected(self):
        self.write_config({
            "sites_folder": "sites",
            "spec_mode": "targeted",
            "features": [
                {
                    "id": "001-one",
                    "target": "wrong-site",
                    "dir": "custom/location/001-one",
                    "stage": "clarify",
                },
            ],
        })
        result = migration.migrate_config(self.path)
        data = yaml.safe_load(self.path.read_text(encoding="utf-8"))
        self.assertEqual(result["migrated"], 0)
        self.assertEqual(data["features"][0]["dir"], "custom/location/001-one")

        self.write_config({
            "sites_folder": "sites",
            "spec_mode": "targeted",
            "features": [
                {"id": "001-one", "dir": "specs/001-one", "stage": "done"},
                {"id": "001-two", "dir": "/specs/001-one/", "stage": "done"},
            ],
        })
        with self.assertRaisesRegex(ValueError, "Duplicate feature dir"):
            migration.migrate_config(self.path)

    def test_invalid_missing_identity_stops_migration(self):
        self.write_config({
            "sites_folder": "sites",
            "spec_mode": "targeted",
            "features": [{"id": "001-one", "stage": "done"}],
        })
        with self.assertRaisesRegex(ValueError, "neither dir nor target"):
            migration.migrate_config(self.path)


if __name__ == "__main__":
    unittest.main()
