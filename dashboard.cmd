@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (
  echo Creating a local environment with Python 3.11...
  py -3.11 -m venv .venv || goto failed
)
if not exist ".venv\dashboard-ready" (
  echo Installing dashboard dependencies. Internet access is needed for this step.
  ".venv\Scripts\python.exe" -m pip install -r requirements-dashboard.txt -c requirements-win.lock || goto failed
  ".venv\Scripts\python.exe" -m backend.services || goto failed
  echo verified> ".venv\dashboard-ready"
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1" %*
if errorlevel 1 goto failed
exit /b 0

:failed
echo Check that Python 3.11 and its Windows launcher are installed and review the error above.
pause
exit /b 1
