@echo off
rem TK 4K porting tool (Windows). Double-click it, then drag a tkinter .py file onto the window.
rem Or drag a .py file (or a folder) onto this .bat. Uses a private .venv next to this file.
cd /d "%~dp0"
set "ARGS=%*"
where py >nul 2>nul && (set "PY=py -3") || (set "PY=python")
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if errorlevel 1 (
  echo Python 3.9 or newer was not found. Install it from python.org and run this again.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  echo First run: setting up a private environment, one time...
  %PY% -m venv .venv
)
.venv\Scripts\python.exe -c "import tk4k, libcst" >nul 2>nul
if errorlevel 1 (
  for %%W in (dist\tk4k-*win*.whl) do set "WHEEL=%%W"
  if not defined WHEEL (
    echo No Windows wheel found in .\dist. Build from source, see README.
    pause
    exit /b 1
  )
  .venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check "%WHEEL%" libcst segno
)
.venv\Scripts\python.exe -m tk4k.port %ARGS%
echo.
echo Finished with status %errorlevel%. 0 = fine, 1 = placeholders to look at, 2 = a file failed.
pause
