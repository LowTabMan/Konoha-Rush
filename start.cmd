@echo off
setlocal
cd /d "%~dp0"
where node.exe >nul 2>nul
if errorlevel 1 (
  echo Konoha Rush needs Node.js. Install Node.js 22.13 or newer.
  pause
  exit /b 1
)
if exist offline\files.json (
  node.exe tools\offline.mjs --open
  if errorlevel 1 pause
  exit /b
)
if not exist node_modules\.bin\vite.cmd (
  call npm.cmd install
  if errorlevel 1 exit /b 1
)
call npm.cmd run dev -- --open
