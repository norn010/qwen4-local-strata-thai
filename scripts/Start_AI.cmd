@echo off
set "BASE_DIR=D:\AI\qwen4unc"
title Qwen4-35B Strata 0.1.76 + DFlash2 AI Server (http://127.0.0.1:8098/v1 + SearXNG)
echo ============================================================
echo   Qwen4-35B-A3B Uncensored IQ4_XS (Strata 0.1.76 + DFlash2 + Wisp Thai + Vision)
echo   Endpoint : http://127.0.0.1:8098/v1
echo   SearXNG  : http://127.0.0.1:8181 (auto-start in WSL2)
echo   Stop     : Close this window or double-click Stop_AI.cmd
echo ============================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -like '*serve.server*strata*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve_strata.ps1" -BaseDir "%BASE_DIR%" -Port 8098
echo.
echo [Server exited with code %ERRORLEVEL%]
pause
