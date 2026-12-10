#!/usr/bin/env bash
set -euo pipefail

INSTALL_DEPS=0
REMOVE_LEGACY=0

for arg in "$@"; do
  case "$arg" in
    --install-deps) INSTALL_DEPS=1 ;;
    --remove-legacy-skill) REMOVE_LEGACY=1 ;;
    *) echo "Unknown flag: $arg (supported: --install-deps, --remove-legacy-skill)" >&2; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PLUGIN_DEST="${HOME}/.gemini/config/plugins/agy-oil-slide"

echo "Installing agy-oil-slide -> ${PLUGIN_DEST}"
mkdir -p "$(dirname "${PLUGIN_DEST}")"
rm -rf "${PLUGIN_DEST}"
mkdir -p "${PLUGIN_DEST}"

for item in plugin.json README.md LICENSE assets rules agents skills; do
  if [ -e "${REPO_ROOT}/${item}" ]; then
    cp -R "${REPO_ROOT}/${item}" "${PLUGIN_DEST}/${item}"
  fi
done

if [ "${REMOVE_LEGACY}" -eq 1 ] && [ -d "${HOME}/.gemini/config/skills/oil-slide" ]; then
  rm -rf "${HOME}/.gemini/config/skills/oil-slide"
  echo "Removed legacy standalone skill: ${HOME}/.gemini/config/skills/oil-slide"
fi

if [ "${INSTALL_DEPS}" -eq 1 ]; then
  python3 -m pip install --upgrade python-pptx pillow playwright pypdfium2
  python3 -m playwright install chromium
fi

if command -v python3 >/dev/null 2>&1; then
  echo ""
  python3 "${PLUGIN_DEST}/skills/agy-oil-slide/scripts/doctor.py" || true
fi

echo ""
echo "Done! Open Antigravity Customizations to manage 'agy-oil-slide'."
