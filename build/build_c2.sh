#!/usr/bin/env bash
# Nightjar C2 서버 PyInstaller 빌드 (Windows)
#
# 사용: ./build_c2.sh
# 결과: dist/nightjar-c2.exe

set -euo pipefail
cd "$(dirname "$0")/.."

DIST_DIR="build/dist"

echo "[*] Nightjar C2 서버 빌드"

if [ ! -d ".venv" ]; then
    echo "[i] .venv 없음, uv 로 생성"
    uv venv .venv
    uv pip install --python .venv/bin/python flask cryptography
fi

.venv/bin/python -m PyInstaller \
    --onefile \
    --name nightjar-c2 \
    --distpath "$DIST_DIR" \
    --workpath "build/work-c2" \
    --specpath "build" \
    --hidden-import cryptography \
    c2/server.py

echo "[+] 빌드 완료: $DIST_DIR/nightjar-c2.exe"
echo "    크기: $(du -h "$DIST_DIR/nightjar-c2.exe" | cut -f1)"
echo ""
echo "[i] 사용:"
echo "    $DIST_DIR/nightjar-c2.exe --port 8443 --no-tls   (HTTP, 데모)"
echo "    $DIST_DIR/nightjar-c2.exe --port 8443            (HTTPS, 실전)"
