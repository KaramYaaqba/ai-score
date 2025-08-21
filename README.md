AI Essay Scorer
================

A desktop app that extracts text from PDF essays, sends pages to OpenAI Vision to transcribe, and scores the essay against rubric criteria.

Run (development)
-----------------

1) Create a `.env` with your key:

	OPENAI_API_KEY=sk-...

2) Install deps:

	pip install -r requirements.txt

3) Launch:

	python main.py

Packaging for macOS (.app)
--------------------------

Requires PyInstaller:

	pip install pyinstaller

Build the app:

	bash package_macos.sh

Output is in `dist/` as a standalone app bundle. To zip for delivery:

	bash package_macos_zip.sh

Gatekeeper note: The app is unsigned. On first open, right-click the app > Open to bypass Gatekeeper. For client distribution, consider signing and notarizing with an Apple Developer ID.

API Key persistence
-------------------

If no `OPENAI_API_KEY` is found, the app will prompt the user and save it to `~/.essay-scorer/.env` for future runs.

Troubleshooting
---------------
- If you see tkinter errors on macOS, install `python-tk`: `brew install python-tk`.
- For PDFs with photos/handwriting, higher DPI improves transcription accuracy.

Windows packaging (.exe)
------------------------

1) Install dev tools:

	pip install -r dev-requirements.txt

2) Build:

	powershell -ExecutionPolicy Bypass -File package_windows.ps1

Output is in `dist/`.

Linux packaging
---------------

1) Install dev tools:

	pip install -r dev-requirements.txt

2) Build:

	bash package_linux.sh

Output is in `dist/`. For AppImage or DEB packaging, consider tools like appimagetool or fpm.

Zero-install bootstrap (alternative)
------------------------------------

If you prefer not to ship binaries, send source + bootstrap scripts:

- macOS/Linux: `bash bootstrap.sh`
- Windows: double-click `bootstrap.bat`

These create a local virtualenv, install dependencies, and launch the app. The API key prompt will save to `~/.essay-scorer/.env`.

