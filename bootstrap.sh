#!/usr/bin/env bash
set -euo pipefail

# One-command bootstrap: create venv, install deps, run the app.

HERE=$(cd "$(dirname "$0")" && pwd)
VENV="$HERE/.venv"

if [ ! -d "$VENV" ]; then
  echo "Creating virtual environment..."
  python3 -m venv "$VENV"
fi

source "$VENV/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r "$HERE/requirements.txt"

echo "Launching app..."
exec python "$HERE/main.py"
