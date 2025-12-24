# kitty_skills

Codex skills for driving and understanding your local development environment via
[Kitty](https://sw.kovidgoyal.net/kitty/) remote control.

This repo currently ships one skill:

- **`terminal-context`** — “see” all Kitty panes/tabs, read scrollback, map ports → processes,
  and send commands/focus panes from low-friction CLI tools (`tc-context`, `tc-output`,
  `tc-send`, `tc-watch`).

The goal is simple: when you say “check the other terminal” or “is the server running?”,
Codex can answer without you copy/pasting output.

---

## Quick setup — if you’ve done this kind of thing before

From the repo root:

```bash
make install
```

In `~/.config/kitty/kitty.conf`:

```conf
allow_remote_control yes
listen_on unix:/tmp/kitty-{user}
```

Restart Kitty.

Test:

```bash
tc-context --summary
```

---

## What gets installed where

`make install` runs `skills/codex/terminal-context/scripts/install.sh`, which:

- Copies the skill to `~/.codex/skills/terminal-context`
- Symlinks the CLI tools to `~/.local/bin`:
  - `tc-context`
  - `tc-output`
  - `tc-send`
  - `tc-watch`

Make sure `~/.local/bin` is on your `PATH`:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

---

## Usage (day-to-day)

### 1) Get a snapshot of all panes/tabs

```bash
tc-context --summary
```

### 2) Find recent errors in a repo’s pane

```bash
tc-output --cwd "$PWD" --lines 200 --match "error|failed|traceback"
```

### 3) Run a command in the matching pane

```bash
tc-send --cwd "$PWD" "npm test"
```

### 4) Wait until a dev server is ready (or a build finishes)

```bash
tc-watch --cwd "$PWD" "ready|listening|compiled" --timeout 90
```

---

## “Just work” socket discovery (important)

Kitty remote control works best with a unix socket (`listen_on …`).

This skill will connect in this order:

1) `TC_KITTY_SOCKET` (explicit override)
2) `KITTY_LISTEN_ON` (automatically set inside Kitty terminals)
3) Auto-scan `/tmp/kitty*` and probe candidates with `kitten @ ls`
4) Last-ditch guesses (`unix:/tmp/kitty-$USER`, `unix:/tmp/kitty`)

This means you can run `tc-*` from *outside* Kitty (e.g. Terminal.app / iTerm),
and it should still find the active socket as long as Kitty is running.

---

## Optional (recommended): zsh hooks for richer metadata

Kitty alone can’t tell you everything (recent commands, exit codes, durations, git dirty state).

To enable that metadata:

1) Open `~/.codex/skills/terminal-context/references/ZSH_HOOKS.md`
2) Paste it into your `~/.zshrc`
3) Restart shells (new tabs/windows)

This populates Kitty `user_vars` and writes a small command history file to:

`~/.local/state/terminal-context/history.jsonl`

---

## Make targets

- `make install` — install skill + tools
- `make smoke` — quick sanity check that `tc-context` can talk to Kitty
- `make uninstall` — remove the installed skill and `tc-*` symlinks

---

## Publishing / GitHub remote

This repo is set up to use:

```bash
git remote -v
# origin  git@github.com:aelaguiz/kitty_skills.git (fetch)
# origin  git@github.com:aelaguiz/kitty_skills.git (push)
```

To push:

```bash
git add -A
git commit -m "Update terminal-context skill"
git push -u origin main
```

