#!/usr/bin/env bash
# Install pdf2zh_next (Precise / v2) into embedded iOS Python site-packages.
#
# Source: PDFMathTranslate-next (git submodule under PDFMathTranslate).
# Target: Frameworks/Python.xcframework/*/lib*/python3.12/site-packages
#
# Usage (from repo root):
#   bash PDFMathTranslate-ios/scripts/install_pdf2zh_next_ios_site_packages.sh
#
# Optional:
#   PDF2ZH_NEXT_SOURCE=/path/to/PDFMathTranslate-next.git
#   PYTHON_VERSION=3.12
#   INSTALL_PDF2ZH_NEXT_PURE_DEPS=1   (default 1) — pip pure-Python deps only
#   INSTALL_BABELDOC_UPGRADE=0        (default 0) — do not pip-upgrade babeldoc (iOS .so arch)
#
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PYTHON_VERSION="${PYTHON_VERSION:-3.12}"
NEXT_SOURCE="${PDF2ZH_NEXT_SOURCE:-${ROOT}/PDFMathTranslate/pdf2zh/kernel/PDFMathTranslate-next.git}"
INSTALL_PURE_DEPS="${INSTALL_PDF2ZH_NEXT_PURE_DEPS:-1}"
INSTALL_BABELDOC_UPGRADE="${INSTALL_BABELDOC_UPGRADE:-0}"

if [[ ! -f "${NEXT_SOURCE}/pyproject.toml" ]]; then
  echo "[pdf2zh_next] ERROR: PDFMathTranslate-next not found at: ${NEXT_SOURCE}" >&2
  echo "  Run: cd PDFMathTranslate && git submodule update --init pdf2zh/kernel/PDFMathTranslate-next.git" >&2
  exit 1
fi

if [[ ! -d "${NEXT_SOURCE}/pdf2zh_next" ]]; then
  echo "[pdf2zh_next] ERROR: pdf2zh_next package missing under ${NEXT_SOURCE}" >&2
  exit 1
fi

PY_HOST=""
if command -v "python${PYTHON_VERSION}" >/dev/null 2>&1; then
  PY_HOST="python${PYTHON_VERSION}"
elif command -v python3 >/dev/null 2>&1; then
  ver="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
  if [[ "${ver}" == "${PYTHON_VERSION}" ]]; then
    PY_HOST="python3"
  fi
fi
if [[ -z "${PY_HOST}" ]]; then
  echo "[pdf2zh_next] ERROR: Python ${PYTHON_VERSION} host interpreter not found (brew install python@${PYTHON_VERSION})." >&2
  exit 1
fi

XC_ROOT="${ROOT}/Frameworks/Python.xcframework"
if [[ ! -d "${XC_ROOT}" ]]; then
  echo "[pdf2zh_next] ERROR: ${XC_ROOT} not found." >&2
  exit 1
fi

discover_site_packages() {
  find "${XC_ROOT}" -type d -path "*/python${PYTHON_VERSION}/site-packages" 2>/dev/null | sort -u
}

SITE_DIRS=()
while IFS= read -r line; do
  [[ -n "${line}" ]] && SITE_DIRS+=("${line}")
done < <(discover_site_packages)

if [[ ${#SITE_DIRS[@]} -eq 0 ]]; then
  echo "[pdf2zh_next] ERROR: no site-packages under ${XC_ROOT} (python${PYTHON_VERSION})." >&2
  exit 1
fi

# Pure-Python runtime deps for pdf2zh_next import chain (no gradio/fastapi/ollama).
# pydantic / pydantic-settings pull macOS pydantic_core wheels — unusable on iOS device.
# Precise on iOS requires a future iOS-built pydantic_core; until then the app uses translate_stream (v1).
PURE_DEPS=(
  tomlkit
  pyyaml
  rich
  httpx
  peewee
  fonttools
  chardet
  configargparse
  toml
  openai
  deepl
)

install_into_site() {
  local site="$1"
  echo "[pdf2zh_next] -> ${site}"

  rm -rf \
    "${site}/pdf2zh_next" \
    "${site}/pdf2zh_next-"*.dist-info \
    "${site}/_editable_impl_pdf2zh_next.pth" \
    "${site}/pdf2zh_next-"*.dist-info 2>/dev/null || true

  cp -R "${NEXT_SOURCE}/pdf2zh_next" "${site}/"
  find "${site}/pdf2zh_next" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true

  if [[ "${INSTALL_PURE_DEPS}" == "1" ]]; then
    "${PY_HOST}" -m pip install --target "${site}" --no-cache-dir --only-binary :none: \
      "${PURE_DEPS[@]}" >/dev/null
  fi

  if [[ "${INSTALL_BABELDOC_UPGRADE}" == "1" ]]; then
    echo "[pdf2zh_next] WARNING: upgrading babeldoc via pip may install macOS wheels into iOS site-packages." >&2
    "${PY_HOST}" -m pip install --upgrade --target "${site}" --no-cache-dir \
      "babeldoc>=0.5.20,<0.6.0" >/dev/null
  fi
}

for site in "${SITE_DIRS[@]}"; do
  install_into_site "${site}"
done

echo "[pdf2zh_next] Installed into ${#SITE_DIRS[@]} site-packages tree(s)."
echo "[pdf2zh_next] Verify: PYTHONPATH=<site> PDF2ZH_EMBEDDED=1 ${PY_HOST} PDFMathTranslate-ios/scripts/check_pdf2zh_next_ios.py"
if [[ "${INSTALL_BABELDOC_UPGRADE}" != "1" ]]; then
  echo "[pdf2zh_next] Note: Precise needs babeldoc.format on device. If check fails on babeldoc, refresh iOS XCFramework site-packages (do not use INSTALL_BABELDOC_UPGRADE=1 for device binaries)."
fi
