# PDF Toolkit — Windows MVP 0.1

A small offline desktop application for Windows 10/11. It provides:

- Merge multiple PDFs
- Extract selected pages to a new PDF
- Optimise PDF content streams (this is not image downsampling)
- Convert JPG/PNG images into a PDF

All document processing happens locally. No files are uploaded.

## Requirements

- Windows 10 or 11
- Python 3.10+ for running from source

## Run from source

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Build Windows executable

Run `build_windows.bat` on a Windows PC with Python installed. The build creates:

`dist\PDF Toolkit\PDF Toolkit.exe`

Distribute the entire `dist\PDF Toolkit` folder as a ZIP, not only the EXE. Test the packaged build on a clean Windows 10/11 machine before selling. A Windows build must be produced on Windows; this development environment cannot certify a Windows executable.

## MVP limitations

- Password-protected PDFs are not supported.
- Compression currently recompresses PDF content streams. It may not reduce scanned/image-heavy PDFs and can sometimes produce a similar or larger file.
- No OCR, PDF-to-Word conversion, digital signatures, batch processing, or cloud sync.
- The app does not overwrite the input file unless the user explicitly chooses the same output path in the save dialog. Avoid doing so.
- PDF output should be reviewed before relying on it for legal, financial, or official use.

## Before commercial release

1. Test on Windows 10 and 11, including non-admin user accounts.
2. Add a privacy policy and support contact.
3. Add app version, publisher details, and a code-signing certificate if budget permits.
4. Confirm third-party dependency licences and include required notices.
5. Add installer/uninstaller and test upgrades.
6. Define refund, support, and update policies.

## Suggested product positioning

**PDF Toolkit — simple offline PDF tools for everyday Windows users.**

Suggested early-access price: RM19.90–RM29.90 one-time, subject to validation. Do not advertise image-heavy compression as guaranteed until a real image downsampling feature is implemented.

## Build on GitHub without installing Python on your computer

This repository includes `.github/workflows/build-windows.yml`. GitHub Actions uses a hosted Windows runner to install the build dependencies, run the automated tests, and package the standalone app.

1. Create a GitHub repository and upload the contents of this project.
2. In the repository, open **Actions** and enable workflows if prompted.
3. Select **Build PDF Toolkit for Windows** and choose **Run workflow**.
4. Wait for the workflow to finish successfully.
5. Open the completed workflow run, find **Artifacts**, and download `PDF-Toolkit-Windows`.
6. Extract the downloaded ZIP and run `PDF Toolkit/PDF Toolkit.exe`.

The downloaded package contains the app and its bundled runtime; the end user does not need to install Python. The artifact is retained for 14 days. This workflow currently creates a portable application folder ZIP, not a signed installer. Test the downloaded build on Windows 10 and Windows 11 before commercial distribution.
