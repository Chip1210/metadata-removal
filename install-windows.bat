@echo off
setlocal

REM Metadata Removal -- Windows installer.

where python >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Install Python 3 from https://python.org and re-run.
    exit /b 1
)

set "INSTALL_DIR=%USERPROFILE%\.metadata-removal"
set "SCRIPT_DIR=%~dp0"

if not exist "%INSTALL_DIR%\venv" (
    echo Creating virtualenv at %INSTALL_DIR%\venv
    python -m venv "%INSTALL_DIR%\venv"
    if errorlevel 1 (
        echo Error: failed to create virtualenv.
        exit /b 1
    )
)

"%INSTALL_DIR%\venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 exit /b 1

"%INSTALL_DIR%\venv\Scripts\python.exe" -m pip install "%SCRIPT_DIR%."
if errorlevel 1 exit /b 1

echo.
echo Installed.
echo   CLI: %INSTALL_DIR%\venv\Scripts\clean-meta.exe
echo   GUI: %INSTALL_DIR%\venv\Scripts\clean-meta-gui.exe
echo.
echo To run by name from any prompt, add this directory to your PATH:
echo   %INSTALL_DIR%\venv\Scripts
echo.
echo (In Windows, search for "Edit the system environment variables", click
echo  Environment Variables..., edit Path under User variables, and add the
echo  directory above.)
endlocal
