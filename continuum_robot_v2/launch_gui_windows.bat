@echo off
REM -----------------------------------------------------------------------------
REM Continuum Robot V2 - Windows launcher
REM -----------------------------------------------------------------------------
REM This script runs the GUI from the local Python virtual environment.
REM If .venv does not exist, it creates it and installs runtime dependencies.
REM -----------------------------------------------------------------------------

setlocal
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM Choose Python launcher. Prefer py -3 on Windows, then python.
where py >nul 2>nul
if %errorlevel%==0 (
    set "PY_CMD=py -3"
) else (
    set "PY_CMD=python"
)

REM Create the virtual environment when it is missing.
if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Creating Python virtual environment...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )

    echo [INFO] Installing runtime dependencies...
    call ".venv\Scripts\activate.bat"
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies.
        pause
        exit /b 1
    )
)

REM Run the GUI with the venv Python interpreter.
".venv\Scripts\python.exe" run_gui.py
if errorlevel 1 (
    echo.
    echo [ERROR] GUI exited with an error.
    pause
)

endlocal
