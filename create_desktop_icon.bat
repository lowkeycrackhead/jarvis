@echo off
setlocal
title Create J.A.R.V.I.S. Desktop Icon
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0create_desktop_icon.ps1"
echo.
pause
endlocal
