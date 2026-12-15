@echo off
setlocal
set "mode=--open-browser"
if /i "%~1"=="--check" set "mode=--check"
python -E -s -B "%~dp0prototypes\p003\workspace_server.py" --port 0 %mode%
if errorlevel 1 (
  echo Ledgerdesk could not start. Check that Python 3.9 or newer is available as python.
  if "%mode%"=="--open-browser" pause
  exit /b 1
)
