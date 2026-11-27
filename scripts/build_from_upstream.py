#!/usr/bin/env python3
"""Build standalone dist/agy-codex-hud.js from an upstream franksde/agy-hud bundle."""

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
    showIcons: false,
    contextValue: "percent",
    usageValue: "remaining",
    debug: false
  };
}'''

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

NEW_SINGLE_LINE = '''function quotaRGB(usagePct) {
  if (usagePct >= 90) return [224, 108, 117];
  if (usagePct >= 75) return [240, 140, 48];
  if (usagePct >= 50) return [229, 192, 123];
  return [134, 214, 148];
}
function rgbFg(rgb) {
  return `\\x1B[38;2;${rgb[0]};${rgb[1]};${rgb[2]}m`;
}
function mixRGB(base, target, ratio) {
  return [
    Math.round(base[0] + (target[0] - base[0]) * ratio),
    Math.round(base[1] + (target[1] - base[1]) * ratio),
    Math.round(base[2] + (target[2] - base[2]) * ratio)
  ];
}
function discreteBlockBar(fillPct, colorPct, width, color) {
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
  if (!color) {
    return fullStr + partStr + emptyStr;
  }
  const fgRGB = quotaRGB(colorPct);
  const dimTrack = [58, 58, 62];
  const emptyFg = rgbFg([110, 110, 118]);
  let out = "";
  if (fullStr !== "") out += `${rgbFg(fgRGB)}${fullStr}${colorReset}`;
  if (partStr !== "") {
    const partialRGB = mixRGB(dimTrack, fgRGB, 0.22 + 0.78 * frac);
    out += `${rgbFg(partialRGB)}${partStr}${colorReset}`;
  }
  if (emptyStr !== "") out += `${emptyFg}${emptyStr}${colorReset}`;
  return out;
}
function windowTag(rawLabel) {
  if (rawLabel === "W") return "7d";
  return rawLabel || "";
}
function joinDot(config, ...parts) {
  const sep = colorize(" \\u00B7 ", colorMuted, config.color);
  return parts.filter((part) => part !== "").join(sep);
}
function renderModeBadge(raw, config) {
  if (!config.showMode || typeof raw !== "string") return "";
  const mode = raw.toLowerCase();
  if (mode === "" || mode === "default") return "";
  const known = modeLabels.get(mode);
  if (known) return colorize(known[0], known[1], config.color);
  if (!/^[a-z][a-z0-9-]{0,23}$/.test(mode)) return "";
  const label = mode.split("-").filter(Boolean).map(title).join(" ");
  return colorize(label, colorYellow, config.color);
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
function renderTitleCustom(raw, config, maxCols = titleColumns) {
  if (!config.showTitle || typeof raw !== "string") return "";
  const text = raw.replace(new RegExp("\\\\p{Cc}", "gu"), " ").replace(new RegExp("(?![\\\\u200C\\\\u200D\\\\u{E0020}-\\\\u{E007F}])\\\\p{Cf}", "gu"), "").trim().split(/\\s+/).filter(Boolean).join(" ");
  if (visibleLen(text) === 0) return "";
  const clipped = visibleLen(text) > maxCols ? `${truncateColumns(text, maxCols - 1)}\\u2026` : text;
  return colorize(clipped, colorCyan, config.color);
}
function contextLeftColor(leftPct) {
  if (leftPct <= 10) return colorRed;
  if (leftPct <= 25) return colorOrange;
  return colorYellow;
}
function singleLineUsage(config, quota, barWidth, compactReset) {
  if (!quota.hasQuota) return "";
  const dotSep = colorize(" \\u00B7 ", colorMuted, config.color);
  const formatWin = (tag, usagePct, reset) => {
    const fillPct = config.usageValue === "remaining" ? 100 - usagePct : usagePct;
    const prefix = tag ? `${colorize(tag, colorMuted, config.color)} ` : "";
    const bar = barWidth > 0 && config.showProgressBar ? `${discreteBlockBar(fillPct, usagePct, barWidth, config.color)} ` : "";
    const val = config.color ? `${rgbFg(quotaRGB(usagePct))}${usageWindowValue(config, usagePct)}${colorReset}` : usageWindowValue(config, usagePct);
    let resetStr = "";
    if (reset !== "") {
      if (compactReset) {
        resetStr = colorize(`(${reset.replace(/\\s+/g, "")}\\u21BB)`, colorMuted, config.color);
      } else {
        resetStr = colorize(` (${reset} \\u21BB)`, colorMuted, config.color);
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
function renderSingleLine(payload, config, width, _modelSegment, ctxPct, quota, branch2, stateLabel) {
  const modeText = renderModeBadge(payload.cycle_mode, config);
  const modelDisplay = payload.model?.display_name || payload.model?.id || "Gemini";
  const shortModel = shortModelName(modelDisplay);
  const modelText = config.showModel && shortModel !== "" ? colorize(`${withIcon(config, "\\uEE9C ", "")}${shortModel}`, colorYellow, config.color) : "";
  const rawPath = payload.workspace?.current_dir || payload.cwd || "";
  const pathFull = config.showCWD && rawPath ? colorize(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "full"), colorGreen, config.color) : "";
  const pathShort = config.showCWD && rawPath ? colorize(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "short"), colorGreen, config.color) : "";
  const pathBase = config.showCWD && rawPath ? colorize(withIcon(config, "\\uF07C ", "") + formatDisplayPath(rawPath, "base"), colorGreen, config.color) : "";
  const titleText = renderTitleCustom(payload.conversation_title, config, titleColumns);
  const titleShort = renderTitleCustom(payload.conversation_title, config, 14);
  const gitText = config.showGitBranch && branch2 !== "" ? colorize(renderGitSegment(branch2, config), colorBlue, config.color) : "";
  const leftPct = clampInt(100 - ctxPct);
  const ctxText = colorize(`Context ${formatInt(leftPct)}% left`, contextLeftColor(leftPct), config.color);
  const ctxCompact = colorize(`Ctx ${formatInt(leftPct)}% left`, contextLeftColor(leftPct), config.color);
  const usageBar10 = singleLineUsage(config, quota, 10, false);
  const usageBar10Tight = singleLineUsage(config, quota, 10, true);
  const usageBar6Tight = singleLineUsage(config, quota, 6, true);
  const usageTextTight = singleLineUsage(config, quota, 0, true);
  const stateText = config.showAgentState ? colorize(stateLabel, stateColor(stateLabel), config.color) : "";
  const costText = renderCost(payload.cost, config);
  const levels = [
    [modeText, modelText, pathFull, titleText, gitText, ctxText, usageBar10, stateText, costText],
    [modeText, modelText, pathFull, titleText, gitText, ctxText, usageBar10, stateText],
    [modeText, modelText, pathFull, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, modelText, pathShort, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, modelText, pathBase, titleText, gitText, ctxText, usageBar10Tight, stateText],
    [modeText, modelText, pathBase, titleText, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, pathBase, titleShort, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, titleShort, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, gitText, ctxText, usageBar6Tight, stateText],
    [modeText, modelText, gitText, ctxText, usageTextTight, stateText],
    [modeText, modelText, ctxText, usageTextTight, stateText],
    [modeText, modelText, ctxCompact, stateText],
    [ctxCompact, stateText]
  ];
  for (const parts of levels) {
    const line = joinDot(config, ...parts);
    if (visibleLen(line) <= width) {
      return line;
    }
  }
  return fit(joinDot(config, ctxCompact, stateText), width);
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

EXACT_REBRANDS = [
    ("version", 'var version = "0.1.19";', 'var version = "0.1.0";'),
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
    ("cli usage line", 'usage: agy-hud [statusline|quota refresh|doctor [--json]|version]', 'usage: agy-codex-hud [statusline|quota refresh|doctor [--json]|version]'),
]

MULTI_REBRANDS = [
    ("fallback return string", 'return "agy-hud";', 'return "agy-codex-hud";', 3),
]

def build(src_path: Path, dst_path: Path) -> None:
    content = src_path.read_text(encoding="utf-8")
    for name, old, new in [
        ("defaultConfig()", OLD_DEFAULT_CONFIG, NEW_DEFAULT_CONFIG),
        ("gitinfo (worktree-first)", OLD_GITINFO, NEW_GITINFO),
        ("render() -> renderSingleLine call", OLD_RENDER_CALL, NEW_RENDER_CALL),
        ("renderSingleLine()", OLD_SINGLE_LINE, NEW_SINGLE_LINE),
        ("renderGitSegment()", OLD_GIT_SEG, NEW_GIT_SEG),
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
