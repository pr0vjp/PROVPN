@echo off
REM PROVPN — VPN to Local Proxy Pool Desktop App
setlocal
set "PATH=C:\Program Files\Docker\Docker\resources\bin;%PATH%"
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" PROVPN.py
) else (
    python PROVPN.py
)
endlocal
