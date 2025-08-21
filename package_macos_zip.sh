#!/usr/bin/env bash
set -euo pipefail

DIST_DIR="dist"
APP_DIR="$DIST_DIR/AI Essay Scorer.app"
ZIP_NAME="AI-Essay-Scorer-macOS.zip"

if [ ! -d "$APP_DIR" ]; then
  echo "App not found at $APP_DIR. Run package_macos.sh first."
  exit 1
fi

rm -f "$DIST_DIR/$ZIP_NAME"
(cd "$DIST_DIR" && zip -r "$ZIP_NAME" "$(basename "$APP_DIR")")

echo "Created $DIST_DIR/$ZIP_NAME"
