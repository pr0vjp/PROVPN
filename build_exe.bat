@echo off
REM Build PROVPN.exe (standalone Windows executable via PyInstaller)
setlocal
cd /d "%~dp0"

set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

"%PY%" -m pip show pyinstaller >nul 2>&1 || "%PY%" -m pip install pyinstaller

"%PY%" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --windowed ^
    --onefile ^
    --name PROVPN ^
    --icon icon.ico ^
    --paths backend ^
    --paths . ^
    --add-data "icon.ico;." ^
    --add-data "desktop\assets\flags;desktop\assets\flags" ^
    --add-data "docker\vpn-proxy;docker\vpn-proxy" ^
    --hidden-import uvicorn.logging ^
    --hidden-import uvicorn.loops ^
    --hidden-import uvicorn.loops.auto ^
    --hidden-import uvicorn.protocols ^
    --hidden-import uvicorn.protocols.http ^
    --hidden-import uvicorn.protocols.http.auto ^
    --hidden-import uvicorn.protocols.websockets ^
    --hidden-import uvicorn.protocols.websockets.auto ^
    --hidden-import uvicorn.lifespan ^
    --hidden-import uvicorn.lifespan.on ^
    --hidden-import sqlalchemy.dialects.sqlite ^
    --hidden-import aiosqlite ^
    --hidden-import apscheduler.schedulers.background ^
    --hidden-import apscheduler.triggers.interval ^
    --hidden-import apscheduler.executors.pool ^
    --hidden-import apscheduler.jobstores.memory ^
    --hidden-import socksio ^
    --hidden-import win32pipe ^
    --hidden-import win32file ^
    --hidden-import win32api ^
    --hidden-import pywintypes ^
    PROVPN.py

if %ERRORLEVEL% NEQ 0 (
    echo [PROVPN] Build FAILED!
    exit /b %ERRORLEVEL%
)

echo.
echo [PROVPN] Build SUCCESS: %CD%\dist\PROVPN.exe
endlocal
