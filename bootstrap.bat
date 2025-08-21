@echo off
setlocal

REM One-command bootstrap: create venv, install deps, run the app.

set HERE=%~dp0
set VENV=%HERE%\.venv

if not exist "%VENV%" (
  echo Creating virtual environment...
  py -3 -m venv "%VENV%"
)

call "%VENV%\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r "%HERE%\requirements.txt"

echo Launching app...
python "%HERE%\main.py"
