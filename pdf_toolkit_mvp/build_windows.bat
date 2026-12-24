@echo off
setlocal
py -3 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pyinstaller --noconfirm --clean --windowed --name "PDF Toolkit" --collect-all pypdf --collect-all PIL app.py
echo.
echo Build complete. Find the app in dist\PDF Toolkit\PDF Toolkit.exe
echo This is an onedir build. Zip the entire "PDF Toolkit" folder for distribution.
pause
