<p align="center">
  <img src="assets/red-thread.png" width="280" alt="A hand holding a red thread that traces a path through a spherical maze">
</p>

<h1 align="center">Hephaestus</h1>

<p align="center">
  A single CLI for keeping a project log.<br>
  Record decisions, findings, lessons, failures, and proposals as you work.
</p>

<p align="center">
  <a href="#install-and-verify">Install</a> ·
  <a href="#choose-a-command">Commands</a> ·
  <a href="#manage-global-codex-instructions">Codex setup</a> ·
  <a href="#log-format-and-location">Log format</a>
</p>

## Install and verify

Install `uv` and Python 3.10 or later, then add `~/.local/bin` to your `PATH`. Run these commands from the repository root.

```sh
uv run --offline --no-config --script install.py
uv run --offline --no-config --script install.py --check
python3 -m unittest discover -s tests -v
hephaestus --help
```

The installer links `~/.local/bin/hephaestus` to `scripts/hephaestus.py`. Changes take effect on the next invocation. The installer refuses to overwrite a conflicting command. Use `--check` to verify the link and global Codex instructions without writing files.

### Upgrade from standalone commands

The installer removes old command links only when they point to this checkout's former scripts. Use `hephaestus decision` instead of `decision`, and likewise for the other commands. Run `hephaestus <command> --help` for usage.

Existing logs keep their original JSONL format. For each project, move the old log directories to their new paths in the table below before recording new entries. For example, move `.decisions/` to `.hephaestus/decisions/`. Check for existing destination files before moving anything. Add `.hephaestus/` to your global Git ignore file to keep local logs out of commits.

## Manage global Codex instructions

The installer also writes [the work log rules](rules/hephaestus.md) to `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). These instructions apply across projects. The repository's own `AGENTS.md` covers development of Hephaestus itself.

On the first install, the installer creates the file or appends a section. Later installs replace only the text bounded by `<!-- hephaestus:begin -->` and `<!-- hephaestus:end -->`. Keep personal instructions outside this section. The installer refuses incomplete or duplicate marker pairs. For an existing hand-written policy, put the two markers on their own lines around just the old policy before installing.

Edit `rules/hephaestus.md` and rerun the installer to deploy updates. The check command exits with a nonzero status if the installed rules are missing or stale. Start a fresh Codex session to pick up changes. A global `AGENTS.override.md` can take precedence over `AGENTS.md`.

## Choose a command

| Command | What to record | Directory |
| --- | --- | --- |
| `decision` | A technical choice and the reasoning behind it | `.hephaestus/decisions/` |
| `finding` | An observation and the evidence needed to verify it | `.hephaestus/findings/` |
| `lesson` | A problem, its confirmed cause, and a fix you verified | `.hephaestus/lessons/` |
| `failure` | What went wrong and under what conditions, even if the cause is unknown | `.hephaestus/failures/` |
| `proposal` | A specific improvement under consideration and its expected benefit | `.hephaestus/proposals/` |

### Example workflow

```sh
hephaestus failure 'The installer stopped' --context 'Installing on a new machine' --evidence 'Refusing to replace ~/.local/bin/hephaestus'
hephaestus finding 'The existing link is broken' --evidence 'ls -l showed a target in a deleted checkout'
hephaestus lesson 'Reinstalling failed after a move' --cause 'The link pointed to the old checkout' --solution 'Removed the stale link, reinstalled, and verified with --check'
hephaestus proposal 'Show the conflicting link target' --context 'The error only names the link' --reason 'Users could identify stale links immediately'
hephaestus decision 'Keep manual conflict resolution' --reason 'A conflicting command may belong to another tool'
```

## Log format and location

Inside a Git working tree, the commands write to the directories above at the repository root. If Git cannot determine the root, they use the current working directory.

The filename is `YYYY-MM-DD.jsonl` in local time. Each entry includes the local timestamp (`timestamp`), the working directory at invocation (`cwd`), and the command-specific fields. All arguments must contain at least one non-whitespace character.

## Add a subcommand

Add the name, help text and required fields to `COMMANDS` in `scripts/hephaestus.py`. Update the rules, examples and tests, then rerun the installer to refresh global instructions.
