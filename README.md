<p align="center">
  <img src="assets/red-thread.png" width="280" alt="A hand holding a red thread that traces a path through a spherical maze">
</p>

<h1 align="center">Hephaestus</h1>

<p align="center">
  Five command-line tools for keeping a project log.<br>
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
command -v decision finding lesson failure proposal
```

The installer links commands in `~/.local/bin` to their source files in `scripts/`. Edits take effect on the next run. The installer creates missing links and stops if it encounters a conflicting file or a broken link. Use `--check` to verify both the links and global Codex rules without changing them.

Before renaming or deleting a command, use `ls -l` to confirm where its link points. Remove only the link for that command.

## Manage global Codex instructions

The installer also writes [the work log rules](rules/hephaestus.md) to `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). These instructions apply across projects. The repository's own `AGENTS.md` covers development of Hephaestus itself.

On the first install, the installer creates the file or appends a section. Later installs replace only the text bounded by `<!-- hephaestus:begin -->` and `<!-- hephaestus:end -->`. Keep personal instructions outside this section. The installer refuses incomplete or duplicate marker pairs. For an existing hand-written policy, put the two markers on their own lines around just the old policy before installing.

Edit `rules/hephaestus.md` and rerun the installer to deploy updates. The check command exits with a nonzero status if the installed rules are missing or stale. Start a fresh Codex session to pick up changes. A global `AGENTS.override.md` can take precedence over `AGENTS.md`.

## Choose a command

| Command | What to record | Directory |
| --- | --- | --- |
| `decision` | A technical choice and the reasoning behind it | `.decisions/` |
| `finding` | An observation and the evidence needed to verify it | `.findings/` |
| `lesson` | A problem, its confirmed cause, and a fix you verified | `.lessons/` |
| `failure` | What went wrong and under what conditions, even if the cause is unknown | `.failures/` |
| `proposal` | A specific improvement under consideration and its expected benefit | `.proposals/` |

### Example workflow

```sh
failure 'The installer stopped' --context 'Installing on a new machine' --evidence 'Refusing to replace ~/.local/bin/decision'
finding 'The existing link is broken' --evidence 'ls -l showed a target in a deleted checkout'
lesson 'Reinstalling failed after a move' --cause 'The link pointed to the old checkout' --solution 'Removed the stale link, reinstalled, and verified with --check'
proposal 'Show the conflicting link target' --context 'The error only names the link' --reason 'Users could identify stale links immediately'
decision 'Keep manual conflict resolution' --reason 'A conflicting command may belong to another tool'
```

## Log format and location

Inside a Git working tree, all five commands write to the directories above at the repository root. If Git cannot determine the root, they use the current working directory.

The filename is `YYYY-MM-DD.jsonl` in local time. Each entry includes the local timestamp (`timestamp`), the working directory at invocation (`cwd`), and the command-specific fields. All arguments must contain at least one non-whitespace character.

## Add a command

1. Create a file such as `scripts/my_command.py`. Start the name with a lowercase letter and use only lowercase letters, digits, and underscores. The installer converts underscores to hyphens. Keep only public commands directly under `scripts/`.
2. Follow the shebang and inline metadata in `scripts/decision.py`. Declare any external packages in `dependencies`. Run `uv run --script scripts/my_command.py --help` to prepare them. Offline execution requires a locally available Python interpreter and dependencies.
3. Run `chmod +x scripts/my_command.py`, add tests, and repeat the installation and verification steps. Run `my-command --help` from outside the repository to verify the command is on your path.
