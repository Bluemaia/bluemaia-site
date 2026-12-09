@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul && (py galeria-atualizar.py) || (python galeria-atualizar.py)
echo.
pause
