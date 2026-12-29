@echo off
setlocal
chcp 65001 >nul
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
cd /d "%~dp0" || exit /b 1
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0LanguageMenu.ps1" %*
set "code=%errorlevel%"
if not defined DREAMCN_TEST pause
exit /b %code%
