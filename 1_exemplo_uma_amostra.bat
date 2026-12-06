@echo off
chcp 65001 >nul
cd /d "%~dp0"
set /p ID=Qual amostra (numero) [10]: 
if "%ID%"=="" set ID=10
python exemplo.py --id %ID%
start "" "saida\exemplo_amostra.png"
pause
