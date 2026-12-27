@echo off
setlocal
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
cd /d "%~dp0" || exit /b 1
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0Install.ps1" -Restore %*
set "code=%errorlevel%"
if not "%code%"=="0" echo Restore failed. See the message above.
if not defined DREAMCN_TEST pause
exit /b %code%


