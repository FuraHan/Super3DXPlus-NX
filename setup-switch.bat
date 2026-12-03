@echo off
rem Super3DXPlus-NX - Nintendo Switch setup (Windows)
rem Run this AFTER building the desktop port (setup.bat), or drag-and-drop an existing Super3DXPlus-* build folder onto this script.
cd /d "%~dp0"
title Super3DXPlus-NX - Nintendo Switch Setup

set "PY="
python --version >nul 2>&1 && set "PY=python"
if not defined PY py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
    echo [ERROR] Python 3 not found in PATH.
    echo Please install Python 3 from https://www.python.org/ ^(tick "Add python.exe to PATH"^)
    pause
    exit /b 1
)

%PY% build.py switch-setup %*
echo.
pause
