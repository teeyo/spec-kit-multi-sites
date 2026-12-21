#!/usr/bin/env python3
"""Coordinate Multi-Sites workflows within one Spec Kit project."""

import argparse
import json
import sys
import uuid
from pathlib import Path


def lock_directory(project_root):
    root = Path(project_root).resolve()
    specify = root / ".specify"
    if not specify.is_dir():
        raise ValueError(f"Not a Spec Kit project: {root} has no .specify directory")
    return specify / ".multi-sites-workflow.lock"


def acquire(project_root):
    lock = lock_directory(project_root)
    token = uuid.uuid4().hex
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise ValueError(
            f"Another Multi-Sites workflow holds {lock}. "
            "Wait for it to finish; do not remove the lock while it is active."
        ) from exc

    owner = lock / "owner.json"
    try:
        owner.write_text(json.dumps({"token": token}) + "\n", encoding="utf-8")
    except OSError:
        if owner.exists():
            owner.unlink()
        lock.rmdir()
        raise
    return token


def release(project_root, token):
    lock = lock_directory(project_root)
    owner = lock / "owner.json"
    try:
        data = json.loads(owner.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read lock owner at {owner}: {exc}") from exc
    if not isinstance(data, dict) or data.get("token") != token:
        raise ValueError("Lock token does not match; the lock was not removed")
    if set(lock.iterdir()) != {owner}:
        raise ValueError(f"Unexpected files in {lock}; the lock was not removed")
    owner.unlink()
    lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("acquire", "release"))
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--token")
    args = parser.parse_args()
    if args.action == "release" and not args.token:
        parser.error("--token is required for release")
    if args.action == "acquire" and args.token:
        parser.error("--token is only valid for release")
    try:
        if args.action == "acquire":
            print(json.dumps({"token": acquire(args.project_root)}))
        else:
            release(args.project_root, args.token)
    except (OSError, ValueError) as exc:
        print(f"Multi-Sites workflow lock error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
