@echo off
title Torres de Hanoi
cd /d "%~dp0"

if exist "%~dp0Torres de Hanoi.exe" (
    start "" "%~dp0Torres de Hanoi.exe"
    exit
)

if exist "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" (
    start "" "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" "%~dp0hanoi.pyw"
    exit
)

start "" pythonw "%~dp0hanoi.pyw" 2>nul || start "" py "%~dp0hanoi.py" 2>nul || start "" python "%~dp0hanoi.py"
exit
