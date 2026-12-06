@echo off
chcp 65001 >nul
cd /d "%~dp0"
python analisar.py
python comparar_publicado.py
start "" "saida\figuras"
pause
