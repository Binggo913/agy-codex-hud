# agy-codex-hud

[English](README.md) | **简体中文**

一个面向 **Google Antigravity CLI (`agy`)** 的 **Codex 风格极简单行状态栏 HUD 插件**，基于 [`franksde/agy-hud`](https://github.com/franksde/agy-hud) 二次定制，安装后**零配置开箱即用**。

![agy-codex-hud 状态栏预览](docs/hud-preview.png)

在 Git 仓库或 Worktree 目录下，还会自动展示 `tree: <branch>` 或 `tree: <worktree>(<branch>)`：

```text
Auto · 4 Neon High · ~/project/cgat · 继续当前任务 · tree: master · Context 52% left · 5h ▮▮▮▮▮▮▮▯▯▯ 67% (4h 38m ↻) · 7d ▮▮▮▮▯▯▯▯▯▯ 35% (5d 21h ↻)
```

## 特性亮点

- **Codex 极简单行风格**：统一使用柔和中点 `·` 分隔，开箱即单行，无需额外配置。
- **左置执行模式与沙箱权限**：`Auto` / `Plan` / `Accept Edits`（可用 `Shift+Tab` 切换）与终端沙箱状态（`Sandbox` / `Full Access`）放最左侧，默认隐藏 `Pro` 徽标与 `Idle` 状态。
- **7 套内置 24-bit TrueColor 配色主题**：`codex`（默认）、`catppuccin`、`tokyo-night`、`nord`、`gruvbox`、`mono`、`light`，支持 `config.json` 或 `AGY_HUD_THEME` 一键切换，并内置 `themes` 命令在终端实时预览。
- **完整可读路径**：家目录自动缩写为 `~`（如 `~/project/cgat`、`/mnt/d/desktop/cgat`），窄终端依次平滑缩略为 `…/parent/dir` → 目录名。
- **会话名与 Git Worktree 优先展示**：显示当前会话标题（`conversation_title`）；普通仓库显示 `tree: <branch>`，Git Worktree 下显示 `tree: <worktree>(<branch>)`。
- **剩余上下文显示**：改为直观的 `Context xx% left`，低余量自动橙/红预警。
- **10 块文字等高竖块配额条带（`▮` / `▯`）**：已用实心块与未用空心边框轮廓严格对齐、一块一块清晰分明；边界块按剩余比例做 24-bit RGB 亮度插值着色；清晰区分 `5h` 与 `7d` 窗口，倒计时后置刷新符号 `(4h 38m ↻)`。
- **零运行时依赖 + 自动探测 Node**：内置预打包 `dist/agy-codex-hud.js`，无需 `npm install`；`hooks/status-line.sh` 在精简 `PATH` 下可自动查找 `nvm`、`fnm`、`Volta`、`mise`、`asdf`、`nodenv`、`n` 及 Homebrew 中的 Node 18+。
- **独立命名空间**：与原版 `agy-hud` 互不冲突（独立插件名、配置目录 `~/.config/agy-codex-hud/`、缓存目录 `~/.cache/agy-codex-hud/`）。

## 运行要求

- **Antigravity CLI `1.1.0+`**（支持 `/statusline` 命令）
- **Node.js `18+`**
- 推荐使用支持 24-bit TrueColor 的终端以获得最佳渐变效果（Windows Terminal、iTerm2、Ghostty、WezTerm、kitty、VS Code 集成终端等均原生支持）。

## 安装方法

### 1. 下载并安装插件

**macOS / Linux：**

```sh
curl -fsSL -o agy-codex-hud.tar.gz \
  https://github.com/Binggo913/agy-codex-hud/releases/latest/download/agy-codex-hud.tar.gz
tar -xzf agy-codex-hud.tar.gz
agy plugin install ./agy-codex-hud
```

**Windows（PowerShell / cmd）：**

```powershell
curl.exe -fsSL -o agy-codex-hud.tar.gz https://github.com/Binggo913/agy-codex-hud/releases/latest/download/agy-codex-hud.tar.gz
tar -xzf agy-codex-hud.tar.gz
agy plugin install .\agy-codex-hud
```

### 2. 在 `agy` 中启用状态栏

在你的 Antigravity CLI 交互式输入框中执行：

**macOS / Linux：**
```text
/statusline ~/.gemini/config/plugins/agy-codex-hud/hooks/status-line.sh
```

**Windows：**
```text
/statusline %USERPROFILE%\.gemini\config\plugins\agy-codex-hud\hooks\status-line.cmd
```

执行后立即生效，无需重启 CLI。

## 个性化配置与配色主题（可选）

不写任何配置文件即可直接获得上述默认效果。如需微调，可创建 `~/.config/agy-codex-hud/config.json`（参考 [`config.example.json`](config.example.json)）：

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

### 预设配色主题与快捷切换

**方式 1 — 在 `agy` 内 0 思考秒切（内置 `PreInvocation` Hook）：**
- `/agy-codex-hud:hud-theme`（全局软链后可用 `/hud-theme`）— **0 思考直接列出 1~7 编号主题清单与当前项**。
- `/agy-codex-hud:hud-theme 1` ~ `7` — **按编号 0 思考毫秒直切**（`1:codex`、`2:catppuccin`、`3:tokyo-night`、`4:nord`、`5:gruvbox`、`6:mono`、`7:light`）。
- `/agy-codex-hud:hud-theme n` / `p` / `<主题名>` — 顺序循环上下套或按名称直切，同样 0 思考、0 token。

**方式 2 — 零延迟纯终端真彩交互选择器（`↑`/`↓` + `Enter`，0 token）：**
```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js theme
```
也可循环 / 指定切换或静态预览全部主题：
```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js set-theme n
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js set-theme catppuccin
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js themes
```

| 主题名 | 风格说明 |
| --- | --- |
| `codex` *(默认)* | 暖金、草绿、清爽青与克制蓝（Codex 极简风） |
| `catppuccin` | Catppuccin Mocha 柔和马卡龙暗色系 |
| `tokyo-night` | 深邃蓝紫与霓虹亮色点缀 |
| `nord` | 低饱和北欧冰蓝护眼冷色调 |
| `gruvbox` | 复古暖暗色调 |
| `mono` | 极简灰阶，仅在上下文/配额低于 25% 预警时亮橙/红 |
| `light` | 专为浅色/白色背景终端调校的高对比配色 |

也可用环境变量 `AGY_HUD_THEME=catppuccin` 临时覆盖主题。

- 想要隐藏 `Sandbox` / `Full Access` 沙箱标签：设 `"show_sandbox": false`。
- 想要显示 Nerd Font 图标（模型/目录/分支）：设 `"show_icons": true`。
- 想要显示 `Idle` / `Working` 状态：设 `"show_agent_state": true`。
- 想要切换回两行模式：设 `"multiline": true`。

## 自检与卸载

运行内置自检：

```sh
node ~/.gemini/config/plugins/agy-codex-hud/dist/agy-codex-hud.js doctor
```

干净卸载：

```text
/statusline delete
```
```sh
agy plugin uninstall agy-codex-hud
```

## 致谢与协议

本项目基于 [`franksde/agy-hud`](https://github.com/franksde/agy-hud)（MIT 协议）二次定制。详见 [`LICENSE`](LICENSE) 与 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
