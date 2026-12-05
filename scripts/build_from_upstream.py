#!/usr/bin/env python3
"""Build standalone dist/agy-codex-hud.js v0.2.0 from an upstream franksde/agy-hud bundle."""

import sys
from pathlib import Path

OLD_DEFAULT_CONFIG = '''function defaultConfig() {
  return {
    showModel: true,
    showProgressBar: true,
    multiline: true,
    color: true,
    showGitBranch: true,
    showCWD: true,
    showAgentState: true,
    showCost: true,
    showTitle: false,
    showMode: true,
    showIcons: true,
    contextValue: "percent",
    usageValue: "remaining",
    debug: false
  };
}'''

NEW_DEFAULT_CONFIG = '''function defaultConfig() {
  return {
    showModel: true,
    showProgressBar: true,
    multiline: false,
    color: true,
    showGitBranch: true,
    showCWD: true,
    showAgentState: false,
    showCost: true,
    showTitle: true,
    showMode: true,
    showSandbox: true,
    showIcons: false,
    theme: "codex",
    contextValue: "percent",
    usageValue: "remaining",
    debug: false
  };
}'''

OLD_MERGE_TAIL = '''  if (typeof patch.show_mode === "boolean") base.showMode = patch.show_mode;
  if (typeof patch.show_icons === "boolean") base.showIcons = patch.show_icons;'''

NEW_MERGE_TAIL = '''  if (typeof patch.show_mode === "boolean") base.showMode = patch.show_mode;
  if (typeof patch.show_sandbox === "boolean") base.showSandbox = patch.show_sandbox;
  if (typeof patch.show_icons === "boolean") base.showIcons = patch.show_icons;
  if (typeof patch.theme === "string" && patch.theme.trim() !== "") base.theme = patch.theme.trim().toLowerCase();'''

OLD_GITINFO = '''function branch(cwd) {
  if (cwd === "") {
    return "";
  }
  let dir;
  try {
    dir = import_node_path3.default.resolve(cwd);
  } catch {
    dir = cwd;
  }
  for (let i = 0; i < 8; i++) {
    const raw = readHEAD(dir);
    if (raw !== null) {
      return parseHEAD(raw.trim());
    }
    const parent = import_node_path3.default.dirname(dir);
    if (parent === dir) {
      break;
    }
    dir = parent;
  }
  return "";
}
function readHEAD(dir) {
  const gitPath = import_node_path3.default.join(dir, ".git");
  let stat;
  try {
    stat = import_node_fs5.default.statSync(gitPath);
  } catch {
    return null;
  }
  if (stat.isDirectory()) {
    try {
      return import_node_fs5.default.readFileSync(import_node_path3.default.join(gitPath, "HEAD"), "utf8");
    } catch {
      return null;
    }
  }
  let raw;
  try {
    raw = import_node_fs5.default.readFileSync(gitPath, "utf8");
  } catch {
    return null;
  }
  let gitDir = parseGitDirFile(raw.trim());
  if (gitDir === "") {
    return null;
  }
  if (!import_node_path3.default.isAbsolute(gitDir)) {
    gitDir = import_node_path3.default.join(dir, gitDir);
  }
  try {
    return import_node_fs5.default.readFileSync(import_node_path3.default.join(gitDir, "HEAD"), "utf8");
  } catch {
    return null;
  }
}'''

NEW_GITINFO = '''function parseWorktreeName(gitDir) {
  const normalized = gitDir.replace(/\\\\/g, "/").replace(/\\/+$/, "");
  const match = normalized.match(/(?:^|\\/)worktrees\\/([^/]+)$/);
  return match ? match[1] : "";
}
function branch(cwd) {
  if (cwd === "") {
    return "";
  }
  let dir;
  try {
    dir = import_node_path3.default.resolve(cwd);
  } catch {
    dir = cwd;
  }
  for (let i = 0; i < 8; i++) {
    const info = readHEAD(dir);
    if (info !== null) {
      const head = parseHEAD(info.head.trim());
      if (info.worktree !== "") {
        if (head !== "" && head !== info.worktree) {
          return `${info.worktree}(${head})`;
        }
        return info.worktree;
      }
      return head;
    }
    const parent = import_node_path3.default.dirname(dir);
    if (parent === dir) {
      break;
    }
    dir = parent;
  }
  return "";
}
function readHEAD(dir) {
  const gitPath = import_node_path3.default.join(dir, ".git");
  let stat;
  try {
    stat = import_node_fs5.default.statSync(gitPath);
  } catch {
    return null;
  }
  if (stat.isDirectory()) {
    try {
      return {
        head: import_node_fs5.default.readFileSync(import_node_path3.default.join(gitPath, "HEAD"), "utf8"),
        worktree: ""
      };
    } catch {
      return null;
    }
  }
  let raw;
  try {
    raw = import_node_fs5.default.readFileSync(gitPath, "utf8");
  } catch {
    return null;
  }
  let gitDir = parseGitDirFile(raw.trim());
  if (gitDir === "") {
    return null;
  }
  if (!import_node_path3.default.isAbsolute(gitDir)) {
    gitDir = import_node_path3.default.join(dir, gitDir);
  }
  try {
    return {
      head: import_node_fs5.default.readFileSync(import_node_path3.default.join(gitDir, "HEAD"), "utf8"),
      worktree: parseWorktreeName(gitDir)
    };
  } catch {
    return null;
  }
}'''

OLD_RENDER_CALL = '''  if (config.multiline) {
    return renderMultiline(payload, config, width, modelSegment, ctxPct, quota, opts.gitBranch ?? "", stateLabel);
  }
  return renderSingleLine(payload, config, width, modelSegment, ctxPct, quota, stateLabel);'''

NEW_RENDER_CALL = '''  if (config.multiline) {
    return renderMultiline(payload, config, width, modelSegment, ctxPct, quota, opts.gitBranch ?? "", stateLabel);
  }
  return renderSingleLine(payload, config, width, modelSegment, ctxPct, quota, opts.gitBranch ?? "", stateLabel);'''

OLD_SINGLE_LINE = '''function renderSingleLine(payload, config, width, modelSegment, ctxPct, quota, stateLabel) {
  const coloredBadge = colorize(modelSegment, colorBlue, config.color);
  const ctx = `Ctx ${contextValue(config, payload.context_window, ctxPct)}`;
  let tokens = tokenDetail(payload.context_window);
  if (tokens !== "" && config.contextValue === "percent") {
    tokens = colorize(tokens, colorMuted, config.color);
  } else {
    tokens = "";
  }
  let usage2 = "";
  if (quota.hasQuota) {
    let text = usageLabel(config, quota, false);
    if (quota.windows.length <= 1 && quota.reset !== "") {
      text += resetSuffix(config, quota.reset);
    }
    usage2 = colorize(text, colorMuted, config.color);
  }
  const stateText = config.showAgentState ? colorize(stateLabel, stateColor(stateLabel), config.color) : "";
  const costText = renderCost(payload.cost, config);
  const titleText = renderTitle(payload.conversation_title, config);
  let bar = "";
  if (config.showProgressBar) {
    bar = progressBar(ctxPct, 10, config.color);
  }
  const levels = [
    [coloredBadge, ctx, tokens, bar, usage2, titleText, stateText, costText],
    [coloredBadge, ctx, tokens, bar, usage2, stateText, costText],
    [coloredBadge, ctx, tokens, bar, usage2, stateText],
    [coloredBadge, ctx, bar, usage2, stateText],
    [coloredBadge, ctx, usage2, stateText],
    [coloredBadge, ctx, stateText],
    [ctx, stateText],
    [`${formatInt(ctxPct)}%`, stateLabel]
  ];
  for (const parts of levels) {
    const line = join(...parts);
    if (visibleLen(line) <= width) {
      return line;
    }
  }
  return fit(`${formatInt(ctxPct)}% ${stateLabel}`, width);
}'''

NEW_SINGLE_LINE = '''var HUD_THEMES = {
  codex: {
    sep: [120, 124, 134],
    modeAuto: [240, 140, 48],
    modePlan: [97, 175, 239],
    modeAccept: [229, 192, 123],
    sandboxOn: [134, 214, 148],
    sandboxOff: [198, 120, 221],
    model: [229, 192, 123],
    path: [152, 195, 121],
    title: [86, 182, 194],
    git: [97, 175, 239],
    ctxOk: [229, 192, 123],
    ctxWarn: [240, 140, 48],
    ctxCrit: [224, 108, 117],
    qHigh: [134, 214, 148],
    qMed: [229, 192, 123],
    qLow: [240, 140, 48],
    qCrit: [224, 108, 117],
    track: [58, 58, 62],
    empty: [110, 110, 118]
  },
  catppuccin: {
    sep: [108, 112, 134],
    modeAuto: [250, 179, 135],
    modePlan: [137, 220, 235],
    modeAccept: [249, 226, 175],
    sandboxOn: [166, 227, 161],
    sandboxOff: [203, 166, 247],
    model: [249, 226, 175],
    path: [166, 227, 161],
    title: [148, 226, 213],
    git: [137, 180, 250],
    ctxOk: [249, 226, 175],
    ctxWarn: [250, 179, 135],
    ctxCrit: [243, 139, 168],
    qHigh: [166, 227, 161],
    qMed: [249, 226, 175],
    qLow: [250, 179, 135],
    qCrit: [243, 139, 168],
    track: [69, 71, 90],
    empty: [108, 112, 134]
  },
  "tokyo-night": {
    sep: [86, 95, 137],
    modeAuto: [255, 158, 100],
    modePlan: [125, 207, 255],
    modeAccept: [224, 175, 104],
    sandboxOn: [115, 218, 202],
    sandboxOff: [187, 154, 247],
    model: [224, 175, 104],
    path: [158, 206, 106],
    title: [125, 207, 255],
    git: [122, 162, 247],
    ctxOk: [224, 175, 104],
    ctxWarn: [255, 158, 100],
    ctxCrit: [247, 118, 142],
    qHigh: [158, 206, 106],
    qMed: [224, 175, 104],
    qLow: [255, 158, 100],
    qCrit: [247, 118, 142],
    track: [47, 51, 77],
    empty: [86, 95, 137]
  },
  nord: {
    sep: [97, 110, 136],
    modeAuto: [208, 135, 112],
    modePlan: [136, 192, 208],
    modeAccept: [235, 203, 139],
    sandboxOn: [163, 190, 140],
    sandboxOff: [180, 142, 173],
    model: [235, 203, 139],
    path: [163, 190, 140],
    title: [136, 192, 208],
    git: [129, 161, 193],
    ctxOk: [235, 203, 139],
    ctxWarn: [208, 135, 112],
    ctxCrit: [191, 97, 106],
    qHigh: [163, 190, 140],
    qMed: [235, 203, 139],
    qLow: [208, 135, 112],
    qCrit: [191, 97, 106],
    track: [67, 76, 94],
    empty: [97, 110, 136]
  },
  gruvbox: {
    sep: [146, 131, 116],
    modeAuto: [254, 128, 25],
    modePlan: [131, 165, 152],
    modeAccept: [250, 189, 47],
    sandboxOn: [184, 187, 38],
    sandboxOff: [211, 134, 155],
    model: [250, 189, 47],
    path: [184, 187, 38],
    title: [142, 192, 124],
    git: [131, 165, 152],
    ctxOk: [250, 189, 47],
    ctxWarn: [254, 128, 25],
    ctxCrit: [251, 73, 52],
    qHigh: [184, 187, 38],
    qMed: [250, 189, 47],
    qLow: [254, 128, 25],
    qCrit: [251, 73, 52],
    track: [60, 56, 54],
    empty: [124, 111, 100]
  },
  mono: {
    sep: [105, 105, 112],
    modeAuto: [232, 232, 238],
    modePlan: [212, 212, 220],
    modeAccept: [220, 220, 226],
    sandboxOn: [168, 168, 176],
    sandboxOff: [218, 218, 226],
    model: [228, 228, 234],
    path: [178, 178, 186],
    title: [202, 202, 210],
    git: [190, 190, 198],
    ctxOk: [198, 198, 206],
    ctxWarn: [240, 156, 66],
    ctxCrit: [224, 108, 117],
    qHigh: [214, 214, 222],
    qMed: [184, 184, 192],
    qLow: [240, 156, 66],
    qCrit: [224, 108, 117],
    track: [58, 58, 62],
    empty: [105, 105, 112]
  },
  light: {
    sep: [130, 136, 148],
    modeAuto: [194, 82, 0],
    modePlan: [0, 112, 160],
    modeAccept: [158, 106, 0],
    sandboxOn: [26, 127, 55],
    sandboxOff: [130, 80, 223],
    model: [154, 103, 0],
    path: [26, 127, 55],
    title: [11, 118, 138],
    git: [9, 105, 218],
    ctxOk: [154, 103, 0],
    ctxWarn: [194, 82, 0],
    ctxCrit: [207, 34, 46],
    qHigh: [26, 127, 55],
    qMed: [154, 103, 0],
    qLow: [194, 82, 0],
    qCrit: [207, 34, 46],
    track: [218, 222, 228],
    empty: [160, 166, 178]
  }
};
var HUD_THEME_NAMES = Object.keys(HUD_THEMES);
function resolveThemeName(config) {
  const envName = (process.env.AGY_HUD_THEME || "").trim().toLowerCase();
  if (envName && Object.prototype.hasOwnProperty.call(HUD_THEMES, envName)) return envName;
  const cfgName = (config?.theme || "codex").trim().toLowerCase();
  if (Object.prototype.hasOwnProperty.call(HUD_THEMES, cfgName)) return cfgName;
  return "codex";
}
function getTheme(config) {
  return HUD_THEMES[resolveThemeName(config)];
}
function rgbFg(rgb) {
  return `\\x1B[38;2;${rgb[0]};${rgb[1]};${rgb[2]}m`;
}
function paintRGB(text, rgb, enabled) {
  if (!enabled || text === "") return text;
  return `${rgbFg(rgb)}${text}${colorReset}`;
}
function mixRGB(base, target, ratio) {
  return [
    Math.round(base[0] + (target[0] - base[0]) * ratio),
    Math.round(base[1] + (target[1] - base[1]) * ratio),
    Math.round(base[2] + (target[2] - base[2]) * ratio)
  ];
}
function quotaRGB(usagePct, theme) {
  if (usagePct >= 90) return theme.qCrit;
  if (usagePct >= 75) return theme.qLow;
  if (usagePct >= 50) return theme.qMed;
  return theme.qHigh;
}
function discreteBlockBar(fillPct, colorPct, width, config, theme) {
  fillPct = clampInt(fillPct);
  colorPct = clampInt(colorPct);
  const scaled = fillPct / 100 * width;
  const full = Math.min(width, Math.floor(scaled + 1e-9));
  const frac = full < width ? scaled - full : 0;
  const hasPartial = frac > 0.01;
  const empty = Math.max(0, width - full - (hasPartial ? 1 : 0));
  const fullStr = "\\u25AE".repeat(full);
  const partStr = hasPartial ? "\\u25AE" : "";
  const emptyStr = "\\u25AF".repeat(empty);
  if (!config.color) {
    return fullStr + partStr + emptyStr;
  }
  const fgRGB = quotaRGB(colorPct, theme);
  let out = "";
  if (fullStr !== "") out += paintRGB(fullStr, fgRGB, true);
  if (partStr !== "") {
    const partialRGB = mixRGB(theme.track, fgRGB, 0.22 + 0.78 * frac);
    out += paintRGB(partStr, partialRGB, true);
  }
  if (emptyStr !== "") out += paintRGB(emptyStr, theme.empty, true);
  return out;
}
function windowTag(rawLabel) {
  if (rawLabel === "W") return "7d";
  return rawLabel || "";
}
function joinDot(config, theme, ...parts) {
  const sep = paintRGB(" \\u00B7 ", theme.sep, config.color);
  return parts.filter((part) => part !== "").join(sep);
}
function renderModeBadge(raw, config, theme) {
  if (!config.showMode || typeof raw !== "string") return "";
  const mode = raw.toLowerCase();
  if (mode === "" || mode === "default") return "";
  if (mode === "auto") return paintRGB("Auto", theme.modeAuto, config.color);
  if (mode === "plan") return paintRGB("Plan", theme.modePlan, config.color);
  if (mode === "accept-edits") return paintRGB("Accept Edits", theme.modeAccept, config.color);
  if (!/^[a-z][a-z0-9-]{0,23}$/.test(mode)) return "";
  const label = mode.split("-").filter(Boolean).map(title).join(" ");
  return paintRGB(label, theme.modeAccept, config.color);
}
function renderSandboxBadge(sandbox, config, theme, compact) {
  if (!config.showSandbox || !sandbox || typeof sandbox.enabled !== "boolean") return "";
  if (sandbox.enabled) {
    return paintRGB(compact ? "Sbx" : "Sandbox", theme.sandboxOn, config.color);
  }
  return paintRGB(compact ? "Full" : "Full Access", theme.sandboxOff, config.color);
}
function formatDisplayPath(rawPath, style) {
  if (typeof rawPath !== "string" || rawPath.trim() === "") return "";
  let p = rawPath.replace(/\\\\/g, "/").replace(/\\/+$/, "") || "/";
  const home = (process.env.HOME || "").replace(/\\\\/g, "/").replace(/\\/+$/, "");
  if (home !== "" && (p === home || p.startsWith(home + "/"))) {
    p = "~" + p.slice(home.length);
  }
  if (style === "full") return p;
  const parts = p.split("/").filter(Boolean);
  if (style === "base") {
    return parts.length > 0 ? parts[parts.length - 1] : p;
  }
  if (parts.length > 2) {
    return `\\u2026/${parts.slice(-2).join("/")}`;
  }
  return p;
}
function renderTitleCustom(raw, config, theme, maxCols = titleColumns) {
  if (!config.showTitle || typeof raw !== "string") return "";
  const text = raw.replace(new RegExp("\\\\p{Cc}", "gu"), " ").replace(new RegExp("(?![\\\\u200C\\\\u200D\\\\u{E0020}-\\\\u{E007F}])\\\\p{Cf}", "gu"), "").trim().split(/\\s+/).filter(Boolean).join(" ");
  if (visibleLen(text) === 0) return "";
  const clipped = visibleLen(text) > maxCols ? `${truncateColumns(text, maxCols - 1)}\\u2026` : text;
  return paintRGB(clipped, theme.title, config.color);
}
function contextLeftRGB(leftPct, theme) {
  if (leftPct <= 10) return theme.ctxCrit;
  if (leftPct <= 25) return theme.ctxWarn;
  return theme.ctxOk;
}
function singleLineUsage(config, theme, quota, barWidth, compactReset) {
  if (!quota.hasQuota) return "";
  const dotSep = paintRGB(" \\u00B7 ", theme.sep, config.color);
  const formatWin = (tag, usagePct, reset) => {
    const fillPct = config.usageValue === "remaining" ? 100 - usagePct : usagePct;
    const prefix = tag ? `${paintRGB(tag, theme.sep, config.color)} ` : "";
    const bar = barWidth > 0 && config.showProgressBar ? `${discreteBlockBar(fillPct, usagePct, barWidth, config, theme)} ` : "";
    const val = paintRGB(usageWindowValue(config, usagePct), quotaRGB(usagePct, theme), config.color);
    let resetStr = "";
    if (reset !== "") {
      if (compactReset) {
        resetStr = paintRGB(`(${reset.replace(/\\s+/g, "")}\\u21BB)`, theme.sep, config.color);
      } else {
        resetStr = paintRGB(` (${reset} \\u21BB)`, theme.sep, config.color);
      }
    }
    return `${prefix}${bar}${val}${resetStr}`;
  };
  if (quota.windows.length > 1) {
    return quota.windows.map((w) => formatWin(windowTag(w.label), w.usagePct, w.reset)).join(dotSep);
  }
  const singleTag = quota.windows.length === 1 ? windowTag(quota.windows[0].label) : "Usage";
  return formatWin(singleTag || "Usage", quota.usagePct, quota.reset);
}
function renderThemePreviewLine(activeConfig, themeName, width) {
  const samplePayload = {
    cwd: "~/project/cgat",
    terminal_width: width || 175,
    plan_tier: "Pro",
    cycle_mode: "auto",
    sandbox: { enabled: false },
    agent_state: "idle",
    conversation_title: "继续当前任务",
    model: { id: "gemini-4-neon-high", display_name: "Gemini 4 Neon (High)" },
    context_window: { total_input_tokens: 480000, context_window_size: 1000000 },
    quota: {
      "gemini-5h": { remaining_fraction: 0.67, reset_in_seconds: 16680 },
      "gemini-weekly": { remaining_fraction: 0.35, reset_in_seconds: 507600 }
    }
  };
  const cfg = { ...activeConfig, multiline: false, color: true, theme: themeName };
  const prevEnv = process.env.AGY_HUD_THEME;
  delete process.env.AGY_HUD_THEME;
  const preview = render(samplePayload, { config: cfg, quota: null, gitBranch: "master" });
  if (prevEnv !== void 0) process.env.AGY_HUD_THEME = prevEnv;
  return preview;
}
function renderThemeGallery(activeConfig) {
  const activeName = resolveThemeName(activeConfig);
  const cols = Math.max(80, (process.stdout?.columns || 160) - 18);
  const lines = [`agy-codex-hud themes (active: ${activeName})`, ""];
  for (const name of HUD_THEME_NAMES) {
    const marker = name === activeName ? "*" : " ";
    const preview = renderThemePreviewLine(activeConfig, name, cols);
    lines.push(`${marker} ${name.padEnd(12)} ${preview}`);
  }
  lines.push("");
  lines.push('Quick switch: node <plugin>/dist/agy-codex-hud.js theme  (or set-theme <name>)');
  return lines.join("\\n");
}
function resolveRequestedTheme(rawArg, activeConfig) {
  const normalized = String(rawArg || "").trim().toLowerCase();
  if (/^[1-9][0-9]*$/.test(normalized)) {
    const num = Number.parseInt(normalized, 10);
    if (num >= 1 && num <= HUD_THEME_NAMES.length) {
      return HUD_THEME_NAMES[num - 1];
    }
    return normalized;
  }
  if (normalized === "n" || normalized === "next") {
    const cur = resolveThemeName(activeConfig);
    const curIdx = Math.max(0, HUD_THEME_NAMES.indexOf(cur));
    return HUD_THEME_NAMES[(curIdx + 1) % HUD_THEME_NAMES.length];
  }
  if (normalized === "p" || normalized === "prev") {
    const cur = resolveThemeName(activeConfig);
    const curIdx = Math.max(0, HUD_THEME_NAMES.indexOf(cur));
    return HUD_THEME_NAMES[(curIdx - 1 + HUD_THEME_NAMES.length) % HUD_THEME_NAMES.length];
  }
  return normalized;
}
function saveThemeConfig(themeName, activeConfig) {
  const normalized = resolveRequestedTheme(themeName, activeConfig ?? loadFromPaths(configPaths()));
  if (!Object.prototype.hasOwnProperty.call(HUD_THEMES, normalized)) {
    throw new Error(`Unknown theme "${themeName}". Supported: 1-${HUD_THEME_NAMES.length}, n, p, ${HUD_THEME_NAMES.join(", ")}`);
  }
  const target = (process.env.AGY_HUD_CONFIG || "").trim() || userConfigPath();
  if (!target) {
    throw new Error("Could not resolve config file path for agy-codex-hud");
  }
  let obj = {};
  try {
    const raw = import_node_fs5.default.readFileSync(target, "utf8");
    const parsed = JSON.parse(stripBom(raw));
    if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) {
      obj = parsed;
    }
  } catch {
  }
  obj.theme = normalized;
  import_node_fs5.default.mkdirSync(import_node_path4.default.dirname(target), { recursive: true });
  import_node_fs5.default.writeFileSync(target, `${JSON.stringify(obj, null, 2)}\\n`, "utf8");
  return { theme: normalized, path: target };
}
function formatThemeRing(activeTheme) {
  return HUD_THEME_NAMES.map((name, i) => name === activeTheme ? `[${i + 1}:${name}]` : `${i + 1}:${name}`).join("  ");
}
function hookTerminateWithMessage(msg) {
  return JSON.stringify({
    injectSteps: [
      {
        errorMessage: {
          userMessage: msg
        }
      }
    ],
    terminationBehavior: "terminate"
  });
}
function handlePreInvocationHook(rawStdin) {
  if (!rawStdin || rawStdin.trim() === "") return "{}";
  let payload;
  try {
    payload = JSON.parse(rawStdin);
  } catch {
    return "{}";
  }
  const userInput = typeof payload?.lastUserInput === "string" ? payload.lastUserInput.trim() : "";
  const match = userInput.match(/^\\/(?:agy-codex-hud:)?hud-theme(?:\\s+([a-z0-9-?]+))?\\s*$/i);
  if (!match) {
    return "{}";
  }
  const arg = (match[1] || "ls").toLowerCase();
  const cfg = loadFromPaths(configPaths());
  const prevTheme = resolveThemeName(cfg);
  if (arg === "ls" || arg === "list" || arg === "?") {
    return hookTerminateWithMessage(`HUD 主题列表：${formatThemeRing(prevTheme)}  — 输入 /hud-theme 1~${HUD_THEME_NAMES.length} 或 /hud-theme n 切换`);
  }
  try {
    const saved = saveThemeConfig(arg, cfg);
    const num = HUD_THEME_NAMES.indexOf(saved.theme) + 1;
    return hookTerminateWithMessage(`HUD 主题已切换：${prevTheme} → [${num}:${saved.theme}]  (${formatThemeRing(saved.theme)})`);
  } catch (err) {
    return hookTerminateWithMessage(`${err?.message || err}  |  ${formatThemeRing(prevTheme)}`);
  }
}
function runInteractiveThemePicker(activeConfig, stdout, stderr) {
  const activeName = resolveThemeName(activeConfig);
  if (!process.stdin.isTTY || !process.stdout.isTTY) {
    stdout(`${renderThemeGallery(activeConfig)}\\n`);
    return Promise.resolve(0);
  }
  let idx = Math.max(0, HUD_THEME_NAMES.indexOf(activeName));
  let renderedLines = 0;
  const draw = () => {
    const cols = Math.max(80, (process.stdout.columns || 160) - 22);
    const lines = [
      `\\x1B[1magy-codex-hud theme picker\\x1B[0m \\x1B[90m(↑/↓ or j/k to move, Enter to apply, Esc/q to cancel)\\x1B[0m`,
      ""
    ];
    for (let i = 0; i < HUD_THEME_NAMES.length; i++) {
      const name = HUD_THEME_NAMES[i];
      const isSel = i === idx;
      const isAct = name === activeName;
      const pointer = isSel ? "\\x1B[38;2;240;140;48m\\u276F\\x1B[0m" : " ";
      const label = isSel ? `\\x1B[1m${name.padEnd(11)}\\x1B[0m` : name.padEnd(11);
      const badge = isAct ? "\\x1B[90m*\\x1B[0m" : " ";
      const preview = renderThemePreviewLine(activeConfig, name, cols);
      lines.push(`${pointer} ${badge} ${label} ${preview}`);
    }
    if (renderedLines > 0) {
      stdout(`\\x1B[${renderedLines}A\\r`);
    }
    for (const line of lines) {
      stdout(`\\x1B[2K${line}\\n`);
    }
    renderedLines = lines.length;
  };
  return new Promise((resolve) => {
    const cleanup = () => {
      try {
        process.stdin.setRawMode(false);
      } catch {
      }
      process.stdin.pause();
      process.stdin.removeListener("data", onData);
      stdout("\\x1B[?25h");
    };
    const onData = (buf) => {
      const s = buf.toString("utf8");
      if (s === "\\x03" || s === "q" || s === "Q" || s === "\\x1B") {
        cleanup();
        stdout("Cancelled.\\n");
        resolve(0);
        return;
      }
      if (s === "\\x1B[A" || s === "k" || s === "K") {
        idx = (idx - 1 + HUD_THEME_NAMES.length) % HUD_THEME_NAMES.length;
        draw();
        return;
      }
      if (s === "\\x1B[B" || s === "j" || s === "J") {
        idx = (idx + 1) % HUD_THEME_NAMES.length;
        draw();
        return;
      }
      if (s === "\\r" || s === "\\n") {
        const chosen = HUD_THEME_NAMES[idx];
        cleanup();
        try {
          const saved = saveThemeConfig(chosen);
          stdout(`Theme set to \\x1B[1m${saved.theme}\\x1B[0m (${saved.path})\\n`);
          stdout(`${renderThemePreviewLine({ ...activeConfig, theme: saved.theme }, saved.theme, process.stdout.columns || 160)}\\n`);
          resolve(0);
        } catch (err) {
          stderr(`${err?.message || err}\\n`);
          resolve(1);
        }
      }
    };
    stdout("\\x1B[?25l");
    try {
      process.stdin.setRawMode(true);
    } catch {
    }
    process.stdin.resume();
    process.stdin.on("data", onData);
    draw();
  });
}
function renderSingleLine(payload, config, width, _modelSegment, ctxPct, quota, branch2, stateLabel) {
  const theme = getTheme(config);
  const modeText = renderModeBadge(payload.cycle_mode, config, theme);
  const sandboxFull = renderSandboxBadge(payload.sandbox, config, theme, false);
  const sandboxShort = renderSandboxBadge(payload.sandbox, config, theme, true);
  const modelDisplay = payload.model?.display_name || payload.model?.id || "Gemini";
  const shortModel = shortModelName(modelDisplay);
  const modelText = config.showModel && shortModel !== "" ? paintRGB(`${withIcon(config, "\\uEE9C ", "")}${shortModel}`, theme.model, config.color) : "";
  const rawPath = payload.workspace?.current_dir || payload.cwd || "";
  const pathFull = config.showCWD && rawPath ? paintRGB(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "full"), theme.path, config.color) : "";
  const pathShort = config.showCWD && rawPath ? paintRGB(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "short"), theme.path, config.color) : "";
  const pathBase = config.showCWD && rawPath ? paintRGB(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "base"), theme.path, config.color) : "";
  const titleText = renderTitleCustom(payload.conversation_title, config, theme, titleColumns);
  const titleShort = renderTitleCustom(payload.conversation_title, config, theme, 14);
  const gitText = config.showGitBranch && branch2 !== "" ? paintRGB(renderGitSegment(branch2, config), theme.git, config.color) : "";
  const leftPct = clampInt(100 - ctxPct);
  const ctxText = paintRGB(`Context ${formatInt(leftPct)}% left`, contextLeftRGB(leftPct, theme), config.color);
  const ctxCompact = paintRGB(`Ctx ${formatInt(leftPct)}% left`, contextLeftRGB(leftPct, theme), config.color);
  const usageBar10 = singleLineUsage(config, theme, quota, 10, false);
  const usageBar10Tight = singleLineUsage(config, theme, quota, 10, true);
  const usageBar6Tight = singleLineUsage(config, theme, quota, 6, true);
  const usageTextTight = singleLineUsage(config, theme, quota, 0, true);
  const stateText = config.showAgentState ? colorize(stateLabel, stateColor(stateLabel), config.color) : "";
  const costText = renderCost(payload.cost, config);
  const levels = [
    [modeText, sandboxFull, modelText, pathFull, titleText, gitText, ctxText, usageBar10, stateText, costText],
    [modeText, sandboxFull, modelText, pathFull, titleText, gitText, ctxText, usageBar10, stateText],
    [modeText, sandboxFull, modelText, pathFull, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, sandboxShort, modelText, pathShort, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, sandboxShort, modelText, pathBase, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, sandboxShort, modelText, pathBase, titleText, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, sandboxShort, modelText, pathBase, titleShort, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, sandboxShort, modelText, titleShort, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, titleShort, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, gitText, ctxText, usageTextTight, stateText],
    [modeText, modelText, ctxText, usageTextTight, stateText],
    [modeText, modelText, ctxCompact, stateText],
    [ctxCompact, stateText]
  ];
  for (const parts of levels) {
    const line = joinDot(config, theme, ...parts);
    if (visibleLen(line) <= width) {
      return line;
    }
  }
  return fit(joinDot(config, theme, ctxCompact, stateText), width);
}'''

OLD_GIT_SEG = '''function renderGitSegment(branch2, config) {
  if (branch2 === "git") {
    return `${withIcon(config, "\\uE725 ", "")}git`;
  }
  return `${withIcon(config, "\\uE725 ", "")}${branch2}`;
}'''

NEW_GIT_SEG = '''function renderGitSegment(branch2, config) {
  return `${withIcon(config, "\\uE725 ", "")}tree: ${branch2}`;
}'''

OLD_VERSION_BRANCH = '''  if (command === "version" || command === "--version" || command === "-v") {
    stdout(`${version}
`);
    return 0;
  }'''

NEW_VERSION_BRANCH = '''  if (command === "version" || command === "--version" || command === "-v") {
    stdout(`${version}
`);
    return 0;
  }
  if (command === "themes") {
    const cfg = loadFromPaths(configPaths());
    stdout(`${renderThemeGallery(cfg)}
`);
    return 0;
  }
  if (command === "set-theme") {
    const targetTheme = args[1] ?? "";
    try {
      const saved = saveThemeConfig(targetTheme);
      const cfg = loadFromPaths(configPaths());
      stdout(`Theme set to ${saved.theme} (${saved.path})
`);
      stdout(`${renderThemePreviewLine(cfg, saved.theme, process.stdout?.columns || 160)}
`);
      return 0;
    } catch (err) {
      stderr(`${err?.message || err}
`);
      return 1;
    }
  }
  if (command === "hook-pre-invocation") {
    const raw = await readStdin(deps.stdin ?? process.stdin, deps.stdinTimeoutMs ?? stdinTimeoutMs);
    stdout(`${handlePreInvocationHook(raw)}
`);
    return 0;
  }
  if (command === "theme") {
    const cfg = loadFromPaths(configPaths());
    if (args[1]) {
      try {
        const saved = saveThemeConfig(args[1], cfg);
        stdout(`Theme set to ${saved.theme} (${saved.path})
`);
        stdout(`${renderThemePreviewLine(cfg, saved.theme, process.stdout?.columns || 160)}
`);
        return 0;
      } catch (err) {
        stderr(`${err?.message || err}
`);
        return 1;
      }
    }
    return await runInteractiveThemePicker(cfg, stdout, stderr);
  }'''

EXACT_REBRANDS = [
    ("version", 'var version = "0.1.19";', 'var version = "0.3.4";'),
    ("probe symbol", 'Symbol("agy-hud.probeAuthRejected")', 'Symbol("agy-codex-hud.probeAuthRejected")'),
    ("scratch prefix", 'var scratchPrefix = "agy-hud-usage-";', 'var scratchPrefix = "agy-codex-hud-usage-";'),
    ("plugin list lookup", 'item?.name === "agy-hud"', 'item?.name === "agy-codex-hud"'),
    ("home config fallback", '"/.config/agy-hud/config.json" : `${deps.homedir}/.config/agy-hud/config.json`', '"/.config/agy-codex-hud/config.json" : `${deps.homedir}/.config/agy-codex-hud/config.json`'),
    ("command detector", '.includes("agy-hud")', '.includes("agy-codex-hud")'),
    ("doctor header", 'lines.push("agy-hud doctor");', 'lines.push("agy-codex-hud doctor");'),
    ("doctor disabled msg", 'not pointing at agy-hud (disabled)', 'not pointing at agy-codex-hud (disabled)'),
    ("doctor not pointing msg", 'not pointing at agy-hud"}', 'not pointing at agy-codex-hud"}'),
    ("doctor unknown msg", 'no usable agy-hud entry', 'no usable agy-codex-hud entry'),
    ("xdg config path", 'join(xdg, "agy-hud", "config.json")', 'join(xdg, "agy-codex-hud", "config.json")'),
    ("home config path", 'join(home, ".config", "agy-hud", "config.json")', 'join(home, ".config", "agy-codex-hud", "config.json")'),
    ("xdg cache path", 'join(xdg, "agy-hud", "quota_cache.json")', 'join(xdg, "agy-codex-hud", "quota_cache.json")'),
    ("home cache path", 'join(home, ".cache", "agy-hud", "quota_cache.json")', 'join(home, ".cache", "agy-codex-hud", "quota_cache.json")'),
    ("cli usage line", 'usage: agy-hud [statusline|quota refresh|doctor [--json]|version]', 'usage: agy-codex-hud [statusline|theme [<name>]|themes|set-theme <name>|quota refresh|doctor [--json]|version]'),
]

MULTI_REBRANDS = [
    ("fallback return string", 'return "agy-hud";', 'return "agy-codex-hud";', 3),
]

def build(src_path: Path, dst_path: Path) -> None:
    content = src_path.read_text(encoding="utf-8")
    for name, old, new in [
        ("defaultConfig()", OLD_DEFAULT_CONFIG, NEW_DEFAULT_CONFIG),
        ("merge() theme+sandbox", OLD_MERGE_TAIL, NEW_MERGE_TAIL),
        ("gitinfo (worktree-first)", OLD_GITINFO, NEW_GITINFO),
        ("render() -> renderSingleLine call", OLD_RENDER_CALL, NEW_RENDER_CALL),
        ("renderSingleLine() + themes", OLD_SINGLE_LINE, NEW_SINGLE_LINE),
        ("renderGitSegment()", OLD_GIT_SEG, NEW_GIT_SEG),
        ("themes subcommand", OLD_VERSION_BRANCH, NEW_VERSION_BRANCH),
    ]:
        count = content.count(old)
        if count != 1:
            raise RuntimeError(f"Expected 1 occurrence of [{name}], found {count}")
        content = content.replace(old, new, 1)

    for name, old, new in EXACT_REBRANDS:
        count = content.count(old)
        if count < 1:
            raise RuntimeError(f"Expected >=1 occurrence of [{name}], found {count}")
        content = content.replace(old, new)

    for name, old, new, expected in MULTI_REBRANDS:
        count = content.count(old)
        if count != expected:
            raise RuntimeError(f"Expected {expected} occurrences of [{name}], found {count}")
        content = content.replace(old, new)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text(content, encoding="utf-8")
    print(f"Built standalone bundle: {dst_path}")

if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
