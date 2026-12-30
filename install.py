"""Link the public scripts into the user's PATH without replacing existing files."""
import argparse
import os
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "scripts"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify links without changes")
    args = parser.parse_args()
    target = Path.home() / ".local" / "bin"
    missing = []
    for script in sorted(SOURCE.glob("*.py")):
        if not re.fullmatch(r"[a-z][a-z0-9_]*", script.stem):
            parser.error(f"Invalid command filename: {script.name}")
        if script.is_symlink() or not script.is_file() or not os.access(script, os.X_OK):
            parser.error(f"Expected executable source file: {script}")
        link = target / script.stem.replace("_", "-")
        if link.is_symlink() and link.resolve() == script:
            print(f"OK {link} -> {script}")
        elif link.exists() or link.is_symlink():
            parser.error(f"Refusing to replace {link}")
        else:
            missing.append((link, script))
    if args.check:
        if missing:
            parser.error("Missing links: " + ", ".join(str(link) for link, _ in missing))
        return
    target.mkdir(parents=True, exist_ok=True)
    for link, script in missing:
        link.symlink_to(script)
        print(f"Linked {link} -> {script}")


if __name__ == "__main__":
    main()
