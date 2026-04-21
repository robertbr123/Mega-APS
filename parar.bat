@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo.
echo  Encerrando Mega APS...
echo.

:: ---- Encerra processo na porta 8080 (API Python) ----
echo  [1/2] Encerrando API (porta 8080)...
set "PID_API="
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| findstr ":8080 " ^| findstr "LISTENING"') do set "PID_API=%%p"
if defined PID_API (
    taskkill /F /PID %PID_API% /T >nul 2>&1
    echo         Processo %PID_API% encerrado.
) else (
    echo         Nao estava rodando.
)

:: ---- Encerra processo na porta 5173 (Frontend Vite) ----
echo  [2/2] Encerrando Frontend (porta 5173)...
set "PID_FRONT="
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| findstr ":5173 " ^| findstr "LISTENING"') do set "PID_FRONT=%%p"
if defined PID_FRONT (
    taskkill /F /PID %PID_FRONT% /T >nul 2>&1
    echo         Processo %PID_FRONT% encerrado.
) else (
    echo         Nao estava rodando.
)

:: ---- Remove marcador ----
if exist "%~dp0mega-aps.pid" del /f /q "%~dp0mega-aps.pid" >nul 2>&1

echo.
echo  Mega APS encerrado.
echo.
timeout /t 2 /nobreak >nul
