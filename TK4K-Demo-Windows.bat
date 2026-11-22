@echo off
rem TK 4K demo launcher (Windows). Double-click it.
rem NOTE: the Windows wheel is built by CI (.github/workflows/wheels.yml); this launcher has not been run on Windows yet.
cd /d "%~dp0"
set PYEXE=
where py >nul 2>nul && set PYEXE=py -3
if "%PYEXE%"=="" where python >nul 2>nul && set PYEXE=python
if "%PYEXE%"=="" goto nopython
%PYEXE% -c "import tk4k" >nul 2>nul && goto run
if not exist .venv\Scripts\python.exe %PYEXE% -m venv .venv
if not exist .venv\Scripts\python.exe goto novenv
set WHEEL=
for %%f in (dist\tk4k-*win*.whl) do set WHEEL=%%f
if "%WHEEL%"=="" goto nowheel
.venv\Scripts\python.exe -m pip install --quiet "%WHEEL%" pillow || goto pipfail
set PYEXE=.venv\Scripts\python.exe
:run
%PYEXE% examples\demo.py %*
if errorlevel 1 goto failed
exit /b 0
:nopython
echo Python 3.9 or newer was not found. Install it from python.org and run this again.
goto end
:novenv
echo Could not create a virtual environment.
goto end
:nowheel
echo No Windows wheel in the dist folder yet. Download it from the project Releases page into dist.
goto end
:pipfail
echo Installing the wheel failed.
goto end
:failed
echo The demo exited with an error.
:end
pause
