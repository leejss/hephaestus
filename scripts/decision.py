#!/usr/bin/env -S uv run --offline --no-config --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Append one technical decision to the local daily log."""
import argparse
import fcntl
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path


def nonempty(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("expected non-empty text")
    return value.strip()


def decision_directory():
    try:
        root = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        ).stdout.removesuffix("\n")
    except (FileNotFoundError, subprocess.CalledProcessError):
        return Path.cwd() / ".decisions"
    return Path(root) / ".decisions"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decision", type=nonempty)
    parser.add_argument("--reason", required=True, type=nonempty)
    args = parser.parse_args()
    now = datetime.now().astimezone()
    row = {
        "timestamp": now.isoformat(timespec="seconds"),
        "session_id": os.getenv("CODEX_SESSION_ID") or os.getenv("CODEX_THREAD_ID"),
        "turn_id": os.getenv("CODEX_TURN_ID"),
        "cwd": os.getcwd(),
        "decision": args.decision,
        "reason": args.reason,
    }
    directory = decision_directory()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = directory / f"{now.date()}.jsonl"
    os.umask(0o077)
    with path.open("a", encoding="utf-8") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(path)


if __name__ == "__main__":
    main()
