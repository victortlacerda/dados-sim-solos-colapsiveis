@echo off
chcp 65001 >nul
cd /d "%~dp0"
setlocal
set REPO=https://github.com/victortlacerda/dados-sim-solos-colapsiveis.git

where git >nul 2>nul || (echo Git nao encontrado. Instale em https://git-scm.com/download/win & pause & exit /b 1)

rem ---- 1a vez: liga esta pasta ao repositorio do GitHub (sem apagar nada local)
if not exist ".git" (
  echo Ligando a pasta ao GitHub pela primeira vez...
  git init -q
  git remote add origin %REPO%
  git fetch -q origin || goto erro
  git branch -M main
  git rev-parse -q --verify origin/main >nul && git reset -q origin/main && git branch -u origin/main
)
git fetch -q origin
git rev-parse -q --verify origin/main >nul || goto primeiro_envio

rem ---- arquivos do GitHub que faltam na pasta sao baixados (nada local e sobrescrito)
for /f "delims=" %%f in ('git ls-files -d') do git checkout -- "%%f"

rem ---- 2) traz o que estiver mais novo no GitHub (guarda suas mudancas e reaplica)
echo Baixando atualizacoes do GitHub...
git pull --rebase --autostash origin main || goto erro
:primeiro_envio

rem ---- 3) mostra o que mudou
git add -A
git diff --cached --quiet && (echo Nada novo para enviar. GitHub ja esta atualizado. & pause & exit /b 0)
echo.
echo Arquivos que serao enviados:
git diff --cached --name-status
echo.

rem ---- 4) mensagem do commit
set MSG=
set /p MSG=Descreva a mudanca (Enter = mensagem automatica): 
if "%MSG%"=="" set MSG=Atualizacao %date% %time:~0,5%

git commit -q -m "%MSG%" || goto erro
echo Enviando para o GitHub...
git push -u origin main || goto erro
echo.
echo Pronto! GitHub atualizado: %REPO:.git=%
pause
exit /b 0

:erro
echo.
echo ERRO - veja a mensagem acima. Nada foi apagado.
echo Se pedir login, entre com sua conta do GitHub na janela que abrir.
pause
exit /b 1
