
Java→Bedrock Converter (Windows EXE build)

This package contains:
- app.py        : GUI using PySimpleGUI
- converter.py  : conversion logic to extract assets and build RP/BP
- requirements.txt

How to run locally (dev):
1. Install Python 3.10+
2. python -m venv venv
3. venv\Scripts\activate
4. pip install -r requirements.txt
5. python app.py

How to build Windows exe with PyInstaller:
1. pip install pyinstaller
2. pyinstaller --onefile --add-data "converter.py;." app.py
3. Find exe in dist\

Alternatively use GitHub Actions to build automatically (workflow included).
