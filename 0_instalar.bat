@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instalando dependencias (numpy, pandas, matplotlib, scikit-learn, tabulate, pytest)...
python -m pip install -r requirements.txt
pause
