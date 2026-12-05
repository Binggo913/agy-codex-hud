# agy-codex-hud

**English** | [简体中文](README.zh-CN.md)

A compact, Codex-inspired **single-line status-line HUD plugin** for the **Google Antigravity CLI (`agy`)**, derived from [`franksde/agy-hud`](https://github.com/franksde/agy-hud).

![agy-codex-hud preview](docs/hud-preview.png)

Inside a Git repository / worktree, the active branch or worktree is shown automatically as `tree: <branch>` or `tree: <worktree>(<branch>)`:

```text
Auto · 4 Neon High · ~/project/cgat · Continue task · tree: master · Context 52% left · 5h ▮▮▮▮▮▮▮▯▯▯ 67% (4h 38m ↻) · 7d ▮▮▮▮▯▯▯▯▯▯ 35% (5d 21h ↻)
```

## Highlights

- **Codex-style minimalist single line** with soft dot separators (`·`), zero configuration needed out of the box.
- **Mode & sandbox permission status first**: Places execution mode (`Auto` / `Plan` / `Accept Edits`, cycled via `Shift+Tab`) and terminal sandbox status (`Sandbox` / `Full Access`) on the far left; omits `Pro` badge and `Idle` state by default.
- **7 built-in 24-bit TrueColor themes**: `codex` (default), `catppuccin`, `tokyo-night`, `nord`, `gruvbox`, `mono`, and `light` — switchable via `config.json` or `AGY_HUD_THEME`, with a built-in live terminal preview command (`themes`).
- **Readable workspace paths**: Shows `~`-shortened paths (e.g. `~/project/cgat` or `/mnt/d/desktop/cgat`) with progressive narrowing on tighter terminals.
- **Conversation title & Git `tree:` display**: Shows active conversation title (`conversation_title`), and displays `tree: <worktree>(<branch>)` inside linked Git worktrees or `tree: <branch>` in normal repositories.
- **Remaining Context**: Displays `Context xx% left` with automatic low-context color warnings.
- **10-block proportional quota bars (`▮` / `▯`)**: Text-height discrete blocks with aligned filled/hollow silhouettes, 24-bit RGB proportional brightness on the partial boundary block, clear `5h` / `7d` tags, and trailing `(4h 38m ↻)` reset timers.
- **Zero runtime dependencies & auto Node discovery**: Pre-bundled `dist/agy-codex-hud.js`; `hooks/status-line.sh` automatically discovers Node 18+ across `nvm`, `fnm`, `Volta`, `mise`, `asdf`, `nodenv`, `n`, and Homebrew.

## Requirements

- **Antigravity CLI `1.1.0+`** (with `/statusline`)
- **Node.js `18+`**
- TrueColor (24-bit RGB) terminal recommended for smooth boundary-block shading (gracefully works everywhere).

## Installation

### 1. Download & Install Plugin

**macOS / Linux:**

```sh
curl -fsSL -o agy-codex-hud.tar.gz \
  https://github.com/Binggo913/agy-codex-hud/releases/latest/download/agy-codex-hud.tar.gz
tar -xzf agy-codex-hud.tar.gz
agy plugin install ./agy-codex-hud
```

**Windows (PowerShell / cmd):**

```powershell
curl.exe -fsSL -o agy-codex-hud.tar.gz https://github.com/Binggo913/agy-codex-hud/releases/latest/download/agy-codex-hud.tar.gz
tar -xzf agy-codex-hud.tar.gz
agy plugin install .\agy-codex-hud
```

### 2. Activate Status Line in `agy`

Inside your interactive `agy` session, run:

**macOS / Linux:**
```text
/statusline ~/.gemini/config/plugins/agy-codex-hud/hooks/status-line.sh
```

**Windows:**
```text
/statusline %USERPROFILE%\.gemini\config\plugins\agy-codex-hud\hooks\status-line.cmd
```

## Configuration & Themes (Optional)

Works out of the box without any config file. To customize, create `~/.config/agy-codex-hud/config.json` (see [`config.example.json`](config.example.json)):

```json
{
  "theme": "codex",
  "multiline": false,
  "show_agent_state": false,
  "show_mode": true,
  "show_sandbox": true,
  "show_git_branch": true,
  "show_title": true,
  "show_icons": false,
  "show_progress_bar": true
}
```

### Color Themes & Quick Switching

**Option 1 — Instant 0-token switch inside `agy` (`PreInvocation` hook):**
- `/agy-codex-hud:hud-theme` (or `/hud-theme` if linked globally) — prints the numbered theme list (`1:codex` .. `7:light`) with **0 model thinking / 0 tokens**.
- `/agy-codex-hud:hud-theme 1` .. `7` — jumps directly to theme #1–#7 locally with **0 model thinking** (`1:codex`, `2:catppuccin`, `3:tokyo-night`, `4:nord`, `5:gruvbox`, `6:mono`, `7:light`).
- `/agy-codex-hud:hud-theme n` / `p` / `<name>` — cycles next/previous or switches by name with **0 model thinking**.

**Option 2 — Zero-latency interactive terminal picker (`↑`/`↓` + `Enter`):**
```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js theme
```
Or cycle / set directly / print the static preview gallery:
```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js set-theme n
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js set-theme catppuccin
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js themes
```

| Theme | Style |
| --- | --- |
| `codex` *(default)* | Warm gold, soft green, crisp cyan, restrained blue (Codex-inspired) |
| `catppuccin` | Catppuccin Mocha pastel dark palette |
| `tokyo-night` | Deep indigo/violet with neon accents |
| `nord` | Low-saturation Arctic cool tones |
| `gruvbox` | Warm retro dark palette |
| `mono` | Calm monochrome gray, highlighting only low-quota/context warnings |
| `light` | High-contrast palette tuned for light/white terminal backgrounds |

You can also override the theme temporarily via `AGY_HUD_THEME=catppuccin`.

- Set `"show_sandbox": false` to hide the `Sandbox` / `Full Access` badge.
- Set `"show_icons": true` if you want Nerd Font icons (`` / `` / ``) restored.
- Set `"show_agent_state": true` to display `Idle` / `Working` / `Tool` states.
- Set `"multiline": true` to switch back to a two-line layout.

## Diagnostics & Uninstall

Check installation health:

```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js doctor
```

Uninstall cleanly:

```text
/statusline delete
```
```sh
agy plugin uninstall agy-codex-hud
```

## Credits & License

Derived from [`franksde/agy-hud`](https://github.com/franksde/agy-hud) (MIT License). See [`LICENSE`](LICENSE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
