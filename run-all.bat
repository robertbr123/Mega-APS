@echo off
REM Inicia backend (API) e frontend (React dev) em janelas separadas.
cd /d "%~dp0"

echo Iniciando API (porta 8080)...
start "Mega APS API"   cmd /k "cd /d %~dp0 && python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8080 --reload"

timeout /t 2 /nobreak >nul

echo Iniciando Frontend (porta 5173)...
start "Mega APS Front" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo ============================================================
echo   Mega APS rodando!
echo   Frontend:  http://localhost:5173
echo   API Docs:  http://localhost:8080/docs
echo ============================================================
echo.
echo Para parar: feche as duas janelas abertas.
pause
