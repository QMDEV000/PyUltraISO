#!/usr/bin/env bash
set -e

APP_NAME="pyultraiso"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/share/pyultraiso"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"

echo "=== PyUltraISO 설치를 시작합니다 ==="

# 1. 필수 의존성 확인 (python3-tk, xorriso)
MISSING_PKGS=""
if ! command -v xorriso >/dev/null 2>&1; then
    MISSING_PKGS="$MISSING_PKGS xorriso"
fi
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
    MISSING_PKGS="$MISSING_PKGS python3-tk"
fi

if [ -n "$MISSING_PKGS" ]; then
    echo "[!] 필수 패키지가 설치되어 있지 않습니다:$MISSING_PKGS"
    if command -v apt >/dev/null 2>&1; then
        echo "-> apt를 통해 필수 패키지를 설치합니다 (비밀번호 입력 필요)..."
        sudo apt update
        sudo apt install -y $MISSING_PKGS
    else
        echo "-> 패키지 관리자를 통해 수동으로 설치 후 다시 실행해 주세요:$MISSING_PKGS"
        exit 1
    fi
fi

# 2. 프로그램 파일 복사
mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$DESKTOP_DIR"
cp "$SCRIPT_DIR/pyultraiso.py" "$INSTALL_DIR/pyultraiso.py"
chmod +x "$INSTALL_DIR/pyultraiso.py"

# 3. 터미널 명령어 심볼릭 링크 생성
ln -sf "$INSTALL_DIR/pyultraiso.py" "$BIN_DIR/$APP_NAME"

# 4. 앱 메뉴(.desktop) 등록 파일 생성
cat > "$DESKTOP_DIR/$APP_NAME.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=PyUltraISO
GenericName=ISO Image Editor
Comment=Lightweight boot-preserving GUI ISO image editor for Linux
Comment[ko]=부팅 무결성을 보존하는 리눅스용 GUI ISO 편집기
Exec=$INSTALL_DIR/pyultraiso.py %f
Icon=media-optical
Terminal=false
Categories=Utility;Archiving;DiscBurning;System;
MimeType=application/x-cd-image;application/x-iso9660-image;
Keywords=ISO;Bootable;Image;UltraISO;CD;DVD;
StartupWMClass=PyUltraISO
EOF

chmod +x "$DESKTOP_DIR/$APP_NAME.desktop"

# 5. 데스크톱 데이터베이스 갱신
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
fi

echo ""
echo "✅ 설치가 완료되었습니다!"
echo " - 앱 메뉴에서 'PyUltraISO'를 검색해 실행할 수 있습니다."
echo " - 파일 관리자에서 .iso 파일을 우클릭하여 열 수도 있습니다."
echo " - 터미널에서 '$APP_NAME' 명령어로도 실행됩니다."

