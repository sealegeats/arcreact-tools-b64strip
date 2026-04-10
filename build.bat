@echo off
:: ─────────────────────────────────────────────────────────────────────────────
:: ArcReact Tools — B64Strip Build Script
:: Run from the folder containing b64strip.py
:: Requires: Python 3.8+  |  pip install pyinstaller
:: Optional: pip install tkinterdnd2   (enables native drag-and-drop)
:: ─────────────────────────────────────────────────────────────────────────────

echo.
echo  ArcReact Tools — B64Strip Build Script
echo  ──────────────────────────────────────────────────

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ERROR: Python not found. Install from python.org and try again.
    pause & exit /b 1
)

:: Install / upgrade dependencies
echo  Installing PyInstaller...
python -m pip install pyinstaller --quiet --upgrade

echo  Installing tkinterdnd2 (optional drag-and-drop support)...
python -m pip install tkinterdnd2 --quiet

:: ── Build ────────────────────────────────────────────────────────────────────
echo  Building executable...
echo.

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "B64Strip" ^
    --clean ^
    b64strip.py

:: ── Result ───────────────────────────────────────────────────────────────────
if exist "dist\B64Strip.exe" (
    echo.
    echo  ✔  Build successful!
    echo     Executable: dist\B64Strip.exe
    echo.
    echo  You can copy B64Strip.exe anywhere on your machine and run it directly.
) else (
    echo.
    echo  ✘  Build failed. Check output above for errors.
)

pause
