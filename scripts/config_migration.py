#!/usr/bin/env python3
"""Normalize legacy Multi-Sites feature entries in project config."""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


LEGACY_FIELDS = {"target", "branch", "created", "updated"}
VALID_STAGES = {
    "specify", "needs_clarification", "ready", "clarify", "plan",
    "checklist", "tasks", "analyze", "implementing", "implemented",
    "converge", "done",
}


def config_path(project_root):
    return (
        Path(project_root).resolve()
        / ".specify"
        / "extensions"
        / "multi-sites"
        / "multi-sites-config.yml"
    )


def derive_dir(feature_id, target, spec_mode, sites_folder):
    if spec_mode not in ("targeted", "single"):
        raise ValueError(f"Cannot migrate feature {feature_id}: invalid spec_mode")

    if target == "core":
        if spec_mode == "targeted":
            return f"specs/{feature_id}"
        return f"specs/core/{feature_id}"
    if spec_mode == "targeted":
        return f"{sites_folder}/{target}/specs/{feature_id}"
    return f"specs/{target}/{feature_id}"


def migrate_config(path):
    if not path.is_file():
        return {"changed": False, "migrated": 0, "removed": 0}
    if yaml is None:
        raise RuntimeError("PyYAML is required to migrate multi-sites config")

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise ValueError(f"Cannot read or parse config {path}: {exc}") from exc

    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a mapping: {path}")

    features = data.get("features")
    if features is None:
        return {"changed": False, "migrated": 0, "removed": 0}
    if not isinstance(features, list):
        raise ValueError(f"Config features must be a list: {path}")

    sites_folder = data.get("sites_folder")
    spec_mode = data.get("spec_mode")
    if not isinstance(sites_folder, str) or not sites_folder.strip():
        raise ValueError("Cannot migrate legacy features: sites_folder is missing")
    if spec_mode not in ("targeted", "single"):
        raise ValueError("Cannot migrate legacy features: spec_mode is missing or invalid")

    migrated = 0
    removed = 0
    normalized_features = []
    seen_dirs = set()

    for index, entry in enumerate(features):
        if not isinstance(entry, dict):
            raise ValueError(f"Feature entry {index + 1} must be a mapping")

        feature_id = entry.get("id")
        if not isinstance(feature_id, str) or not feature_id.strip():
            raise ValueError(f"Feature entry {index + 1} has no valid id")

        dir_value = entry.get("dir")
        if dir_value:
            if not isinstance(dir_value, str) or not dir_value.strip():
                raise ValueError(f"Feature {feature_id} has an invalid dir")
            normalized_dir = dir_value.strip().replace("\\", "/").strip("/")
        else:
            target = entry.get("target")
            if not isinstance(target, str) or not target.strip():
                raise ValueError(
                    f"Feature {feature_id} has neither dir nor target; "
                    "fix it manually before migrating"
                )
            normalized_dir = derive_dir(
                feature_id, target.strip(), spec_mode, sites_folder.strip().strip("/")
            )
            migrated += 1

        if normalized_dir in seen_dirs:
            raise ValueError(f"Duplicate feature dir after migration: {normalized_dir}")
        seen_dirs.add(normalized_dir)

        normalized = dict(entry)
        for field in LEGACY_FIELDS:
            if field in normalized:
                del normalized[field]
                removed += 1
        normalized["id"] = feature_id.strip()
        normalized["dir"] = normalized_dir

        stage = normalized.get("stage")
        if stage is not None and stage not in VALID_STAGES:
            raise ValueError(f"Feature {feature_id} has unknown stage: {stage}")

        normalized_features.append(normalized)

    data["features"] = normalized_features
    changed = migrated > 0 or removed > 0
    if changed:
        rendered = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
        atomic_write(path, rendered)
    return {"changed": changed, "migrated": migrated, "removed": removed}


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    args = parser.parse_args()
    try:
        result = migrate_config(config_path(args.project_root))
        print(json.dumps(result))
        return 0
    except Exception as exc:
        print(f"Multi-Sites config migration error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
