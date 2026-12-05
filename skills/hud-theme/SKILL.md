---
name: hud-theme
description: >-
  Switch the color theme of the agy-codex-hud status line interactively with
  arrow keys and Enter, or directly by theme name (codex, catppuccin,
  tokyo-night, nord, gruvbox, mono, light). Use when the user invokes
  /hud-theme or asks to change the HUD color theme.
---

# Switch `agy-codex-hud` Color Theme

Use this skill to switch the active color theme of the `agy-codex-hud` status line.

## Supported Themes

- `codex` — Warm gold, soft green, crisp cyan, restrained blue (default)
- `catppuccin` — Catppuccin Mocha pastel dark palette
- `tokyo-night` — Deep indigo/violet with neon accents
- `nord` — Low-saturation Arctic cool tones
- `gruvbox` — Warm retro dark palette
- `mono` — Minimal monochrome gray, highlighting only low-quota/context warnings
- `light` — High-contrast palette for light/white terminal backgrounds

## Procedure

1. **Check for a direct argument**: If the user already named one of the 7 supported themes (for example `/hud-theme nord` or `/hud-theme catppuccin`), skip Step 2 and apply it directly in Step 3.
2. **Interactive picker (`↑`/`↓` + `Enter`)**: Otherwise, immediately call `ask_question` with one single-select question listing the 7 themes (do not ask extra clarifying questions first):
   - `codex — 默认 Codex 极简暖金/草绿/克制蓝`
   - `catppuccin — Catppuccin Mocha 柔和马卡龙暗色`
   - `tokyo-night — Tokyo Night 深蓝紫霓虹极客风`
   - `nord — Nord 低饱和北欧冰蓝护眼风`
   - `gruvbox — Gruvbox 复古暖暗色调`
   - `mono — 极简灰阶（仅低余量预警亮色）`
   - `light — 浅色/白色终端高对比配色`
3. **Apply the selected theme**: Extract the lowercase theme key (`codex`, `catppuccin`, `tokyo-night`, `nord`, `gruvbox`, `mono`, or `light`) and run:
   ```sh
   node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js set-theme <theme>
   ```
   - If `node` is not in `PATH`, locate it via `$HOME/.nvm`, `fnm`, `volta`, or Homebrew, or directly merge `"theme": "<theme>"` into `~/.config/agy-codex-hud/config.json` while preserving all existing keys.
4. **Confirm concisely**: Report the newly active theme in one short sentence and note that the bottom status line will update on the next redraw.
