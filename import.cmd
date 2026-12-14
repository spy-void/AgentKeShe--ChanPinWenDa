@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0scripts\import.ps1" %*
if errorlevel 1 (
  pause
  exit /b 1
)
