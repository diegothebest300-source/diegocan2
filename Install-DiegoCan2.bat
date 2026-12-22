@echo off
title Install DiegoCan2
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-DiegoCan2.ps1"
if errorlevel 1 (
  echo.
  echo Installation did not complete. Read the message above and try again.
  pause
)
