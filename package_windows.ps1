param(
  [string]$Python = "python"
)

# Build a standalone Windows .exe using PyInstaller
# Requires: pip install -r dev-requirements.txt

$ErrorActionPreference = "Stop"

$AppName = "AI Essay Scorer"
$Entry = "main.py"
$Icon = ""

& $Python -m PyInstaller `
  --name "$AppName" `
  --windowed `
  --noconsole `
  $([string]::IsNullOrEmpty($Icon) ? "" : "--icon `"$Icon`"") `
  --add-data ".env;." `
  "$Entry"

Write-Host "Build finished. See dist/ folder."
