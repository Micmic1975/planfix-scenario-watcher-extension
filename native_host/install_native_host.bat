@echo off
setlocal

cd /d "%~dp0.."

echo Planfix Scenario Watcher Native Host Installer
echo.
echo Supported browsers:
echo   Comet
echo   Yandex
echo   Chrome
echo   Edge
echo   All
echo.

set /p EXTENSION_ID=Enter extension ID: 
if "%EXTENSION_ID%"=="" (
  echo Extension ID is required.
  pause
  exit /b 1
)

set /p BROWSER=Enter browser [Comet/Yandex/Chrome/Edge/All]: 
if "%BROWSER%"=="" set BROWSER=Comet

powershell.exe -ExecutionPolicy Bypass -File "%~dp0install_native_host.ps1" -ExtensionId "%EXTENSION_ID%" -Browser "%BROWSER%"
echo.
pause
