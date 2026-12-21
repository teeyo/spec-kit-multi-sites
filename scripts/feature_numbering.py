#!/usr/bin/env python3
"""Find used feature numbers for one Multi-Sites target."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


PREFIX = re.compile(r"^([0-9]{3})-.+")


def target_key(target):
    if not target:
        raise ValueError("Target must not be empty")
    safe = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    return "".join(chr(byte) if byte in safe else f"%{byte:02X}" for byte in target.encode("utf-8"))


def number_from_name(name):
    match = PREFIX.match(name)
    return match.group(1) if match else None


def used_numbers(target, spec_dir, tracked_ids, refs):
    key = target_key(target)
    numbers = set()
    directory = Path(spec_dir)
    if directory.exists():
        if not directory.is_dir():
            raise ValueError(f"Spec path is not a directory: {directory}")
        for entry in directory.iterdir():
            number = number_from_name(entry.name)
            if entry.is_dir() and number is not None:
                numbers.add(number)
    for feature_id in tracked_ids:
        number = number_from_name(feature_id)
        if number is None:
            raise ValueError(f"Tracked feature ID has no three-digit prefix: {feature_id}")
        numbers.add(number)
    prefix = f"multi-sites/{key}/"
    for ref in refs:
        if ref.startswith("refs/heads/"):
            branch = ref.removeprefix("refs/heads/")
            if not branch.startswith(prefix):
                continue
            name = branch[len(prefix):]
        elif ref.startswith("refs/remotes/"):
            remote_and_branch = ref.removeprefix("refs/remotes/")
            marker = f"/{prefix}"
            if marker not in remote_and_branch:
                continue
            name = remote_and_branch.rsplit(marker, 1)[1]
        else:
            continue
        number = number_from_name(name)
        if number is not None:
            numbers.add(number)
    return key, sorted(numbers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--spec-dir", required=True)
    parser.add_argument("--tracked-id", action="append", default=[])
    args = parser.parse_args()
    try:
        root = Path(args.project_root).resolve()
        directory = Path(args.spec_dir)
        if not directory.is_absolute():
            directory = root / directory
        result = subprocess.run(
            ["git", "-C", str(root), "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"],
            check=True,
            capture_output=True,
            text=True,
        )
        key, numbers = used_numbers(args.target, directory, args.tracked_id, result.stdout.splitlines())
        highest = max((int(number) for number in numbers), default=0)
        suggestion = f"{highest + 1:03d}" if highest < 999 else None
        print(json.dumps({"target_key": key, "used_numbers": numbers, "suggested_number": suggestion}))
    except subprocess.CalledProcessError as exc:
        print(f"Multi-Sites numbering error: git: {exc.stderr.strip()}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Multi-Sites numbering error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
