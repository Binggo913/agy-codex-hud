#!/usr/bin/env sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
OUT_DIR="${1:-$REPO_ROOT/release}"
PKG_NAME="agy-codex-hud"

STAGE_PARENT=$(mktemp -d)
trap 'rm -rf "$STAGE_PARENT"' EXIT
STAGE="$STAGE_PARENT/$PKG_NAME"

mkdir -p "$STAGE/hooks" "$STAGE/dist" "$STAGE/docs" "$STAGE/skills/hud-theme" "$OUT_DIR"
OUT_DIR=$(CDPATH= cd -- "$OUT_DIR" && pwd)

cp "$REPO_ROOT/plugin.json" \
   "$REPO_ROOT/hooks.json" \
   "$REPO_ROOT/config.example.json" \
   "$REPO_ROOT/README.md" \
   "$REPO_ROOT/README.zh-CN.md" \
   "$REPO_ROOT/LICENSE" \
   "$REPO_ROOT/THIRD_PARTY_NOTICES.md" \
   "$STAGE/"

cp "$REPO_ROOT/hooks/status-line.sh" "$REPO_ROOT/hooks/status-line.cmd" "$REPO_ROOT/hooks/theme-hook.sh" "$STAGE/hooks/"
chmod 0755 "$STAGE/hooks/status-line.sh" "$STAGE/hooks/theme-hook.sh"
cp "$REPO_ROOT/dist/agy-codex-hud.js" "$STAGE/dist/"
cp "$REPO_ROOT/docs/hud-preview.png" "$STAGE/docs/"
cp "$REPO_ROOT/skills/hud-theme/SKILL.md" "$STAGE/skills/hud-theme/"

tar -C "$STAGE_PARENT" -czf "$OUT_DIR/$PKG_NAME.tar.gz" "$PKG_NAME"

if command -v zip >/dev/null 2>&1; then
  (cd "$STAGE_PARENT" && zip -qr "$OUT_DIR/$PKG_NAME.zip" "$PKG_NAME")
elif command -v python3 >/dev/null 2>&1; then
  python3 -c "
import os, sys, zipfile
root, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
    for dp, _, fns in os.walk(root):
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            zf.write(full, os.path.relpath(full, os.path.dirname(root)))
" "$STAGE" "$OUT_DIR/$PKG_NAME.zip"
fi

echo "Packaged:"
ls -lh "$OUT_DIR/$PKG_NAME.tar.gz" "$OUT_DIR/$PKG_NAME.zip"
