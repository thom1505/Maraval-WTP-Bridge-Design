@echo off
setlocal
cd /d "%~dp0"
if not exist ".r53env\Scripts\python.exe" py -3.11 -m venv .r53env
if not exist ".r53env\Scripts\python.exe" goto :failed
".r53env\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :failed
".r53env\Scripts\python.exe" run_all.py --workers 2
if errorlevel 1 goto :failed
pause
exit /b 0
:failed
echo Run stopped. Check the first error above and any logs in the replication folder.
pause
exit /b 1
