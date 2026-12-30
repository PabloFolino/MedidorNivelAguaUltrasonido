@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py -3)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo No se encontro Python 3. Descargalo de https://www.python.org/downloads/
  pause
  exit /b 1
)
%PY% -c "import coppeliasim_zmqremoteapi_client" 2>nul
if errorlevel 1 %PY% -m pip install -r requirements.txt
%PY% medidor_virtual.py %*
pause
