@echo off
set "SEARXNG_DIR=D:\AI\searxng"
title Stop Local AI + SearXNG (Free RAM & VRAM)
echo Stopping Strata, Vision, and WSL2 SearXNG...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -like '*serve.server*strata*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force"
if exist "%SEARXNG_DIR%\stop.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%SEARXNG_DIR%\stop.ps1"
) else (
    wsl --shutdown
)
echo.
echo Done! All AI processes and WSL2 stopped (RAM + VRAM freed).
timeout /t 3 /nobreak >nul
