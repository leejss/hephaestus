#!/usr/bin/env -S uv run --offline --no-config --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Append an engineering event to the current project's daily log."""
import argparse
import fcntl
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path


COMMANDS = {
    "decision": ("Record a technical choice.", ("reason",)),
    "finding": ("Record a verified observation.", ("evidence",)),
    "lesson": ("Record a problem and a verified fix.", ("cause", "solution")),
    "failure": ("Record an observed failure.", ("context", "evidence")),
    "proposal": ("Record a proposed improvement.", ("context", "reason")),
}


def nonempty(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("expected non-empty text")
    return value.strip()


def log_directory(kind):
    try:
        root = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        ).stdout.removesuffix("\n")
    except (FileNotFoundError, subprocess.CalledProcessError):
        root = Path.cwd()
    return Path(root) / ".hephaestus" / f"{kind}s"


def main():
    parser = argparse.ArgumentParser(prog="hephaestus", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, (description, fields) in COMMANDS.items():
        command = commands.add_parser(name, help=description, description=description)
        command.add_argument(name, type=nonempty)
        for field in fields:
            command.add_argument(f"--{field}", required=True, type=nonempty)
    values = vars(parser.parse_args())
    kind = values.pop("command")
    now = datetime.now().astimezone()
    row = {
        "timestamp": now.isoformat(timespec="seconds"),
        "cwd": os.getcwd(),
        **values,
    }
    os.umask(0o077)
    directory = log_directory(kind)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = directory / f"{now.date()}.jsonl"
    with path.open("a", encoding="utf-8") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(path)


if __name__ == "__main__":
    main()
