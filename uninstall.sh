#!/usr/bin/env bash
set -e

rm -rf "$HOME/.local/share/pyultraiso"
rm -f "$HOME/.local/bin/pyultraiso"
rm -f "$HOME/.local/share/applications/pyultraiso.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

echo "🗑️ PyUltraISO가 시스템에서 제거되었습니다."

