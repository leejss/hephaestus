#!/usr/bin/env -S uv run --offline --no-config --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Append one lesson learned to the local daily log."""
from _shared.daily_log import record


if __name__ == "__main__":
    record("lesson", __doc__, "cause", "solution")
