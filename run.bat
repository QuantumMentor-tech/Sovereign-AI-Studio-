@echo off
setlocal enabledelayedexpansion

:: ============================================================
::  ForgeMind Studio — Launcher
::  Double-click this file to install or run the project.
:: ============================================================

title ForgeMind Studio

:: Move to the folder where this .bat file lives
cd /d "%~dp0"

echo.
echo  ============================================================
echo   ForgeMind Studio — Offline SLM Training Toolkit
echo  ============================================================
echo.
echo   1.  Install / update dependencies  (PyTorch CPU + requirements.txt)
echo   2.  Run ForgeMind Studio           (python main.py)
echo   3.  Exit
echo.
set /p CHOICE=  Enter your choice (1, 2, or 3): 

if "%CHOICE%"=="1" goto INSTALL
if "%CHOICE%"=="2" goto RUN
if "%CHOICE%"=="3" goto END

echo.
echo   Invalid choice. Please enter 1, 2, or 3.
echo.
pause
goto END


:: ============================================================
::  Option 1 — Install dependencies
:: ============================================================
:INSTALL
echo.
echo  ------------------------------------------------------------
echo   Checking for Python...
echo  ------------------------------------------------------------

where python >nul 2>&1
if errorlevel 1 (
    echo.
    echo   [ERROR] Python was not found on your PATH.
    echo.
    echo   Install Python 3.10 or higher from:
    echo   https://www.python.org/downloads/
    echo.
    echo   Make sure to tick "Add Python to PATH" during installation.
    echo.
    pause
    goto END
)

for /f "tokens=*" %%V in ('python --version 2^>^&1') do set PYVER=%%V
echo   Found: %PYVER%
echo.

:: Check if a virtual environment exists; create one if not
if not exist ".venv\Scripts\activate.bat" (
    echo  ------------------------------------------------------------
    echo   Creating virtual environment (.venv)...
    echo  ------------------------------------------------------------
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo   [ERROR] Failed to create virtual environment.
        echo   Make sure the 'venv' module is available for your Python install.
        echo.
        pause
        goto END
    )
    echo   Virtual environment created.
    echo.
)

echo  ------------------------------------------------------------
echo   Activating virtual environment...
echo  ------------------------------------------------------------
call .venv\Scripts\activate.bat
echo   Virtual environment active.
echo.

echo  ------------------------------------------------------------
echo   Step 1 of 2 — Installing PyTorch (CPU build)...
echo  ------------------------------------------------------------
echo.
echo   This may take a few minutes depending on your connection.
echo.
pip3 install torch torchvision
if errorlevel 1 (
    echo.
    echo   [WARNING] PyTorch installation may have encountered an issue.
    echo   Check the output above for details.
    echo.
) else (
    echo.
    echo   PyTorch installed successfully.
    echo.
)

echo  ------------------------------------------------------------
echo   Step 2 of 2 — Installing remaining dependencies...
echo  ------------------------------------------------------------
echo.
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo   [WARNING] Some packages may have failed to install.
    echo   Check the output above for details.
    echo.
) else (
    echo.
    echo   All dependencies installed successfully.
)

echo.
pause
goto END


:: ============================================================
::  Option 2 — Run the program
:: ============================================================
:RUN
echo.
echo  ------------------------------------------------------------
echo   Checking for virtual environment...
echo  ------------------------------------------------------------

if not exist ".venv\Scripts\activate.bat" (
    echo.
    echo   [ERROR] Virtual environment not found.
    echo.
    echo   Run this launcher and choose option 1 first to install
    echo   dependencies, then choose option 2 to run the program.
    echo.
    pause
    goto END
)

call .venv\Scripts\activate.bat
echo   Virtual environment active.
echo.

echo  ------------------------------------------------------------
echo   Starting ForgeMind Studio...
echo  ------------------------------------------------------------
echo.
python main.py

echo.
echo  ------------------------------------------------------------
echo   ForgeMind Studio exited.
echo  ------------------------------------------------------------
echo.
pause
goto END


:: ============================================================
::  Exit
:: ============================================================
:END
endlocal
