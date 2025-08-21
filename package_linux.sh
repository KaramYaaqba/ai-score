#!/usr/bin/env bash
set -euo pipefail

# Build a standalone Linux AppImage-like folder with PyInstaller onedir
# Requires: pip install -r dev-requirements.txt

APP_NAME="ai-essay-scorer"
ENTRY="main.py"
ICON_PATH=""

${PYTHON:-python3} -m PyInstaller \
  --name "$APP_NAME" \
  --windowed \
  ${ICON_PATH:+--icon "$ICON_PATH"} \
  --add-data ".env:." \
  "$ENTRY"

echo "Build finished. See dist/ folder."
