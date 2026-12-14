@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
  echo Drag a portrait PNG onto this file to create a new layered PSD.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Run.ps1" -ImagePath "%~f1" -Output "%~dp0runs\%~n1-%RANDOM%-%RANDOM%"
if errorlevel 1 (echo See-through failed.) else (echo Finished. See the runs folder.)
pause
