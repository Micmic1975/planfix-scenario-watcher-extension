@echo off
setlocal

cd /d "%~dp0.."

echo Planfix Scenario Watcher Native Host Uninstaller
echo.
echo Supported browsers:
echo   Comet
echo   Yandex
echo   Chrome
echo   Edge
echo   All
echo.

set /p BROWSER=Enter browser [Comet/Yandex/Chrome/Edge/All]: 
if "%BROWSER%"=="" set BROWSER=Comet

powershell.exe -ExecutionPolicy Bypass -File "%~dp0uninstall_native_host.ps1" -Browser "%BROWSER%"
echo.
pause
