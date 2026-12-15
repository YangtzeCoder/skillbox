#!/usr/bin/env python3
"""Back up, list or restore one project file."""

import argparse
import os
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

FIELD = r"[a-z0-9]+(?:-[a-z0-9]+)*"
STAMP = "%Y%m%d-%H%M%S"


def name_field(value):
    if not re.fullmatch(FIELD, value):
        raise argparse.ArgumentTypeError(f"expected lowercase kebab-case, got {value!r}")
    return value


def paths(args):
    root = Path(args.project_root).resolve(strict=True)
    source = (root / args.source).resolve()
    relative = source.relative_to(root)
    files = (root / args.backup_dir).resolve() / "files"
    history = files / relative
    if history.resolve() != history:
        raise ValueError("symlinks in the backup tree are not supported")
    if source == files or files in source.parents:
        raise ValueError("cannot back up or restore inside the backup tree")
    if source.exists() and not source.is_file():
        raise ValueError(f"expected a regular file: {source}")
    return source, history


def backup(source, history, description, tags=()):
    if not source.is_file():
        raise ValueError(f"missing source file: {source}")
    history.mkdir(parents=True, exist_ok=True)
    tail = "--" + description + "".join("+" + tag for tag in tags) + source.suffix
    with TemporaryDirectory(dir=history) as staging:
        temp = Path(staging) / "copy"
        shutil.copy2(source, temp)
        while True:
            now = datetime.now()
            destination = history / (now.strftime(STAMP) + tail)
            try:
                # Publish the completed copy without replacing an existing name.
                os.link(temp, destination)
                return destination
            except FileExistsError:
                time.sleep(1 - now.microsecond / 1_000_000)


def versions(source, history):
    if not history.exists():
        return []
    pattern = re.compile(
        rf"[0-9]{{8}}-[0-9]{{6}}--{FIELD}(?:\+{FIELD})*{re.escape(source.suffix)}"
    )
    result = []
    for path in history.iterdir():
        if not pattern.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            continue
        try:
            datetime.strptime(path.name[:15], STAMP)
        except ValueError:
            continue
        result.append(path)
    return sorted(result, reverse=True)


def select_version(candidates, version):
    if version is not None:
        for path in candidates:
            if path.name == version:
                return path
        raise ValueError(f"unknown backup filename: {version!r}")
    if not candidates:
        raise ValueError("no backups found")
    stamp = candidates[0].name[:15]
    latest = [path for path in candidates if path.name[:15] == stamp]
    if len(latest) > 1:
        raise ValueError("choose --version from the latest backups:\n" +
                         "\n".join(path.name for path in latest))
    return latest[0]


def restore(source, history, version):
    selected = select_version(versions(source, history), version)
    print(f"Selected: {selected.name}", flush=True)
    if source.exists():
        saved = backup(source, history, "before-restore")
        print(f"Saved: {saved}", flush=True)
    source.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=source.parent) as staging:
        temp = Path(staging) / "copy"
        shutil.copy2(selected, temp)
        os.replace(temp, source)
    print(f"Restored: {selected} -> {source}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("backup", "list", "restore"):
        command = commands.add_parser(name)
        command.add_argument("--project-root", required=True)
        command.add_argument("--backup-dir", required=True)
        command.add_argument("--source", required=True, help="File path in the project")
        if name == "backup":
            command.add_argument("--description", required=True, type=name_field)
            command.add_argument("--tag", type=name_field, action="append", default=[])
        elif name == "restore":
            command.add_argument("--version", help="Exact backup filename (default: latest)")
    args = parser.parse_args()
    try:
        source, history = paths(args)
        if args.command == "backup":
            print(backup(source, history, args.description, args.tag))
        elif args.command == "list":
            for path in versions(source, history):
                print(path)
        else:
            restore(source, history, args.version)
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"{args.command}: {error}")


if __name__ == "__main__":
    main()
