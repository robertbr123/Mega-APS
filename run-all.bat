@echo off
REM Inicia backend (API) e frontend (React em PRODUCAO) em janelas separadas.
REM Para rodar em modo dev com hot-reload, use run-dev.bat.
cd /d "%~dp0"

echo Iniciando API (porta 8080)...
start "Mega APS API"   cmd /k "cd /d %~dp0 && python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8080 --reload"

timeout /t 2 /nobreak >nul

echo Gerando build de producao do frontend...
cd /d "%~dp0frontend"
call npm run build
if errorlevel 1 (
    echo.
    echo ERRO no build do frontend. Veja a mensagem acima.
    pause
    exit /b 1
)

echo Iniciando Frontend em PRODUCAO (porta 5173)...
start "Mega APS Front (prod)" cmd /k "cd /d %~dp0frontend && npm run start"

timeout /t 3 /nobreak >nul

echo.
echo ============================================================
echo   Mega APS rodando em PRODUCAO!
echo   Frontend:  http://localhost:5173   (build estatico)
echo   Rede:      http://SEU-IP:5173
echo   API Docs:  http://localhost:8080/docs
echo ============================================================
echo.
echo Dica: ao alterar codigo do frontend, rode este .bat de novo
echo       para gerar um novo build.
echo.
echo Para parar: feche as duas janelas abertas.
pause
