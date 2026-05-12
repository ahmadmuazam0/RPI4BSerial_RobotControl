@echo off
REM -----------------------------------------------------------------------------
REM Continuum Robot V2 - Windows PyInstaller build script
REM -----------------------------------------------------------------------------
REM Builds a Windows executable from this project.
REM Recommended output is one-folder mode for faster startup and fewer Qt issues.
REM Output:
REM   dist\ContinuumRobotV2\ContinuumRobotV2.exe
REM -----------------------------------------------------------------------------

setlocal
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

where py >nul 2>nul
if %errorlevel%==0 (
    set "PY_CMD=py -3"
) else (
    set "PY_CMD=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Creating Python virtual environment...
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

echo [INFO] Installing build dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
if errorlevel 1 (
    echo [ERROR] Failed to install build dependencies.
    pause
    exit /b 1
)

echo [INFO] Building Windows executable...
pyinstaller ^
    --noconfirm ^
    --clean ^
    --windowed ^
    --onedir ^
    --name ContinuumRobotV2 ^
    --icon assets\continuum_robot_v2.ico ^
    run_gui.py

if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo [OK] Build complete:
echo   dist\ContinuumRobotV2\ContinuumRobotV2.exe
echo.
echo You can copy the whole dist\ContinuumRobotV2 folder to another Windows PC.
pause
endlocal
