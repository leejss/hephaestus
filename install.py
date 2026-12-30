"""Install the Hephaestus CLI and global Codex instructions."""
import argparse
import os
import re
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "scripts"
RULES = ROOT / "rules" / "hephaestus.md"
BEGIN = "<!-- hephaestus:begin -->"
END = "<!-- hephaestus:end -->"


def render_rules(current, rules):
    """Replace only the marked lines or append a new section."""
    body = rules.replace("\r\n", "\n").strip()
    marker = re.compile(r"<!--\s*/?\s*hephaestus\b", re.I)
    if not body or marker.search(body):
        raise ValueError(f"Empty rules or reserved marker in {RULES}")
    newline = "\r\n" if "\r\n" in current else "\n"
    block = newline.join((BEGIN, body.replace("\n", newline), END))
    if not marker.search(current):
        separator = "" if not current else newline if current.endswith("\n") else newline * 2
        return current + separator + block + newline

    matches = list(re.finditer(r"(?m)^" + re.escape(BEGIN) + r"\r?\n"
                               + r"(?s:.*?)^" + re.escape(END) + r"(?=\r?$)", current))
    if len(marker.findall(current)) != 2 or len(matches) != 1:
        raise ValueError("Invalid or duplicate Hephaestus markers. Inspect AGENTS.md before retrying.")
    section = matches[0]
    return current[:section.start()] + block + current[section.end():]


def write_rules(path, original, updated):
    """Replace the file atomically after checking for concurrent edits."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        temp_path.write_bytes(updated)
        if original is not None:
            temp_path.chmod(stat.S_IMODE(path.stat().st_mode))
        if (path.read_bytes() if path.exists() else None) != original:
            raise ValueError(f"{path} changed during installation. Retry.")
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the CLI link and Codex rules without writing")
    args = parser.parse_args()
    target = Path.home() / ".local" / "bin"
    script = SOURCE / "hephaestus.py"
    link = target / "hephaestus"
    if script.is_symlink() or not script.is_file() or not os.access(script, os.X_OK):
        parser.error(f"Expected executable source file: {script}")
    installed = link.is_symlink() and link.exists() and link.samefile(script)
    if not installed and (link.exists() or link.is_symlink()):
        parser.error(f"Refusing to replace {link}")
    # Match only links owned by this checkout, including broken upgrade links.
    legacy = {target / name: f"{name}.py" for name in
              ("decision", "finding", "lesson", "failure", "proposal")}
    legacy[Path.home() / ".codex/scripts/log_decision.py"] = "decision.py"

    def owned(path):
        if not path.is_symlink():
            return False
        dest = path.resolve()
        return dest.name == legacy[path] and dest.parent.is_dir() and dest.parent.samefile(SOURCE)

    obsolete = [path for path in legacy if owned(path)]
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    agents = (codex / "AGENTS.md").resolve()
    try:
        original = agents.read_bytes() if agents.exists() else None
        updated = render_rules((original or b"").decode(), RULES.read_text(encoding="utf-8")).encode()
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if (codex / "AGENTS.override.md").exists():
        print("Warning: AGENTS.override.md may shadow the global AGENTS.md.")
    if updated == original:
        print(f"OK {agents} (Hephaestus rules)")
    if installed:
        print(f"OK {link} -> {script}")
    if args.check:
        if not installed:
            parser.error(f"Missing link: {link}")
        if obsolete:
            parser.error(f"Obsolete links: {obsolete}")
        if original != updated:
            parser.error(f"Missing or outdated Hephaestus rules in {agents}")
        return
    target.mkdir(parents=True, exist_ok=True)
    if not installed:
        link.symlink_to(script)
        print(f"Linked {link} -> {script}")
    if updated != original:
        try:
            write_rules(agents, original, updated)
        except (ValueError, OSError) as error:
            parser.error(str(error))
        print(f"Updated {agents} (Hephaestus rules)")
    for path in obsolete:
        if owned(path):
            path.unlink()
            print(f"Removed obsolete link {path}")


if __name__ == "__main__":
    main()
