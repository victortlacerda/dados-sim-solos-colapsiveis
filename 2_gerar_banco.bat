@echo off
chcp 65001 >nul
cd /d "%~dp0"
set /p N=Quantas amostras [5000]: 
if "%N%"=="" set N=5000
python gerar_banco.py --n %N%
type saida\log_execucao.txt
pause
