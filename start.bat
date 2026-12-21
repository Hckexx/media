@echo off
setlocal
cd /d "%~dp0"
title My Video Saver

REM First-run setup installs or locates Python, yt-dlp and FFmpeg.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 (
  echo.
  echo Setup could not finish. Read the message above, then run start.bat again.
  pause
  exit /b 1
)

set "PYTHON_EXE="
where py.exe >nul 2>nul && set "PYTHON_EXE=py.exe"

REM Prefer a real per-user Python install over the Microsoft Store execution alias.
if not defined PYTHON_EXE (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%~fD\python.exe" set "PYTHON_EXE=%%~fD\python.exe"
  )
)

if not defined PYTHON_EXE (
  for /f "delims=" %%P in ('where python.exe 2^>nul') do (
    echo %%P | findstr /i "\WindowsApps\" >nul
    if errorlevel 1 if not defined PYTHON_EXE set "PYTHON_EXE=%%P"
  )
)

if not defined PYTHON_EXE (
  echo Python could not be found after setup.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/
  start "" "https://www.python.org/downloads/windows/"
  pause
  exit /b 1
)

if "%PYTHON_EXE%"=="py.exe" (
  py.exe -3 "%~dp0app.py"
) else (
  "%PYTHON_EXE%" "%~dp0app.py"
)
if errorlevel 1 (
  echo.
  echo My Video Saver stopped because of an error. See the message above.
  pause
)
endlocal
