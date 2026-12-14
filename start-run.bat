@echo off
chcp 65001 >nul
setlocal EnableExtensions DisableDelayedExpansion
title YanAgent Run
rem 普通运行入口使用 PyCharm Run，不接入断点调试器。
if /i "%~1"=="--check" goto check
if not "%~1"=="" goto usage
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-pycharm-desktop.ps1" -Mode Run
set "YAN_LAUNCH_RESULT=%errorlevel%"
pause
exit /b %YAN_LAUNCH_RESULT%
:check
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-pycharm-desktop.ps1" -Mode Run -Check
exit /b %errorlevel%
:usage
echo [YanAgent] 用法：start-run.bat 或 start-run.bat --check
exit /b 2
