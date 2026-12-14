@echo off
chcp 65001 >nul
setlocal EnableExtensions DisableDelayedExpansion
title YanAgent Debug
rem 调试入口由 PyCharm 启动后端，再连接外部后端桌面。
if /i "%~1"=="--check" goto check
if not "%~1"=="" goto usage
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-pycharm-desktop.ps1" -Mode Debug
set "YAN_LAUNCH_RESULT=%errorlevel%"
pause
exit /b %YAN_LAUNCH_RESULT%
:check
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-pycharm-desktop.ps1" -Mode Debug -Check
exit /b %errorlevel%
:usage
echo [YanAgent] 用法：start-debug.bat 或 start-debug.bat --check
exit /b 2
