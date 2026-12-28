@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Space Shooter

echo ========================================
echo           SPACE SHOOTER
echo ========================================
echo.

where py >nul 2>nul
if not errorlevel 1 (
    set "PY=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] Python 3 is not installed or not in PATH.
        echo Install Python 3.10+ from https://www.python.org/
        echo During installation, enable "Add Python to PATH".
        pause
        exit /b 1
    )
    set "PY=python"
)

if not exist "main.py" (
    echo [ERROR] main.py was not found.
    echo Keep this BAT file in the same folder as main.py.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating virtual environment...
    %PY% -m venv .venv
    if errorlevel 1 goto :error
)

echo [2/3] Checking game dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo [3/3] Starting Space Shooter...
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto :error

echo.
echo Game closed.
pause
exit /b 0

:error
echo.
echo [ERROR] Something went wrong. The message above should explain why.
pause
exit /b 1
