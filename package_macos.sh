#!/usr/bin/env bash
set -euo pipefail

# Build a standalone macOS .app using PyInstaller (recommended onedir bundle)
# Requires: pip install pyinstaller

APP_NAME="AI Essay Scorer"
ENTRY="main.py"
ICON_PATH=""

${PYTHON:-python} -m PyInstaller \
  --name "$APP_NAME" \
  --windowed \
  ${ICON_PATH:+--icon "$ICON_PATH"} \
  --add-data ".env:." \
  "$ENTRY"

echo "\nBuild finished. App bundle and binary are in the dist/ folder."
echo "If the app prompts for API key, it will save it under ~/.essay-scorer/.env."

