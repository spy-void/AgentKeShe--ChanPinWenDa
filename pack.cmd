@echo off
cd /d "%~dp0"
runtime\python.exe -X utf8 -m scripts.bundle %*
if errorlevel 1 (
  echo Packaging failed
  pause
  exit /b 1
)
echo Package verified in delivery
