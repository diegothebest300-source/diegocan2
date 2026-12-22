@echo off
title DiegoCan2
py gui.py
if errorlevel 1 (
  echo.
  echo Could not start DiegoCan2. Make sure Python and Ollama are installed.
  pause
)
