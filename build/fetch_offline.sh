#!/usr/bin/env bash
# Nightjar 오프라인 빌드 패키지 준비 (인터넷 연결된 PC 에서 실행)
#
# 폐쇄망 Windows 10 PC 에 반입할 파일을 한 폴더에 모은다.
# 결과: build/offline-pkg/ 폴더 (USB 로 복사해서 가져가면 됨)
#
# 사용: ./fetch_offline.sh [amd64|arm64] [python-version]
#   기본: amd64, 3.11

set -euo pipefail
cd "$(dirname "$0")/.."

ARCH="${1:-amd64}"
PY_VER="${2:-3.11}"
# python.org 는 patch 버전이 필요 (3.11 → 3.11.9)
PY_FULL="${PY_VER}"
if [[ "$PY_VER" == *.* && "$PY_VER" != *.*.* ]]; then
    # 3.11 → 3.11.9 (최신 patch)
    case "$PY_VER" in
        3.11) PY_FULL="3.11.9" ;;
        3.12) PY_FULL="3.12.4" ;;
        3.10) PY_FULL="3.10.14" ;;
        *) PY_FULL="${PY_VER}.0" ;;
    esac
fi
OUT="build/offline-pkg"

if [ "$ARCH" = "amd64" ]; then
    EMBED_ARCH="amd64"
    UV_ARCH="x86_64-pc-windows-msvc"
else
    EMBED_ARCH="arm64"
    UV_ARCH="aarch64-pc-windows-msvc"
fi

echo "=========================================="
echo "  Nightjar 오프라인 빌드 패키지"
echo "  아키텍처: $ARCH"
echo "  Python: $PY_FULL"
echo "  출력: $OUT/"
echo "=========================================="

rm -rf "$OUT"
mkdir -p "$OUT/wheels" "$OUT/bin"

# ── 1. Python 임베디드 ───────────────────────────────────────────────
echo ""
echo "[1/4] Python 임베디드 다운로드..."
PY_EMBED_URL="https://www.python.org/ftp/python/${PY_FULL}/python-${PY_FULL}-embed-${EMBED_ARCH}.zip"
curl -L --fail -o "$OUT/bin/python-embed.zip" "$PY_EMBED_URL"
SIZE=$(du -h "$OUT/bin/python-embed.zip" | cut -f1)
echo "    ✓ python-embed.zip ($SIZE)"

# ── 2. uv ────────────────────────────────────────────────────────────
echo ""
echo "[2/4] uv 다운로드..."
UV_VERSION="0.7.0"
UV_URL="https://github.com/astral-sh/uv/releases/download/${UV_VERSION}/uv-${UV_ARCH}.zip"
curl -L --fail -o "$OUT/bin/uv.zip" "$UV_URL"
SIZE=$(du -h "$OUT/bin/uv.zip" | cut -f1)
echo "    ✓ uv.zip ($SIZE)"

# ── 3. wheel (pip download) ──────────────────────────────────────────
echo ""
echo "[3/4] wheel 다운로드 (Windows)..."

# 임시 venv 로 pip download
TMP_VENV=$(mktemp -d)
python3 -m venv "$TMP_VENV" 2>/dev/null || .venv/bin/python -m venv "$TMP_VENV" 2>/dev/null
"$TMP_VENV/bin/pip" install --quiet pip 2>/dev/null || true

# Windows amd64 wheel 다운로드
PLATFORM_FLAGS=(
    --platform win_amd64
    --python-version "$PY_VER"
    --implementation cp
    --abi "cp${PY_VER/./}"
    --only-binary :all:
)
if [ "$ARCH" = "arm64" ]; then
    PLATFORM_FLAGS=(
        --platform win_arm64
        --python-version "$PY_VER"
        --implementation cp
        --abi "cp${PY_VER/./}"
        --only-binary :all:
    )
fi

"$TMP_VENV/bin/pip" download \
    "${PLATFORM_FLAGS[@]}" \
    --dest "$OUT/wheels" \
    flask \
    cryptography \
    mss \
    pillow \
    psutil \
    pyinstaller \
    2>&1 | grep -E "^\s+Downloading|Saved|ERROR" | tail -10

# pywin32 (Windows 전용)
"$TMP_VENV/bin/pip" download \
    "${PLATFORM_FLAGS[@]}" \
    --dest "$OUT/wheels" \
    pywin32 \
    2>&1 | grep -E "^\s+Downloading|Saved|ERROR" | tail -5

WHEEL_COUNT=$(ls "$OUT/wheels"/*.whl 2>/dev/null | wc -l | tr -d ' ')
echo "    ✓ ${WHEEL_COUNT}개 wheel"

rm -rf "$TMP_VENV"

# ── 4. 소스 코드 ─────────────────────────────────────────────────────
echo ""
echo "[4/4] 소스 코드 복사..."
for d in c2 implant build demo docs; do
    if [ -d "$d" ]; then
        cp -r "$d" "$OUT/"
    fi
done
cp README.md "$OUT/" 2>/dev/null || true
cp DEPLOY.md "$OUT/" 2>/dev/null || true
echo "    ✓ 소스 복사 완료"

# ── 정리 ─────────────────────────────────────────────────────────────
echo ""
echo "=========================================="
echo "  완료: $OUT/"
echo "=========================================="
echo ""
echo "  내용:"
echo "    bin/python-embed.zip   Python ${PY_FULL} 임베디드"
echo "    bin/uv.zip             uv"
echo "    wheels/                ${WHEEL_COUNT}개 .whl"
echo "    c2/ implant/ build/    소스"
echo "    DEPLOY.md              폐쇄망 안 절차"
echo ""
echo "  다음: $OUT/ 를 USB 로 복사 → DEPLOY.md 참고"
echo "=========================================="
