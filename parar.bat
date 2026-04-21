@echo off
setlocal
cd /d "%~dp0"

echo.
echo  Encerrando Mega APS...
echo.

:: Para todos os processos uvicorn (API Python)
echo  [1/2] Encerrando API (uvicorn / Python)...
for /f "tokens=2" %%p in ('tasklist /fi "imagename eq python.exe" /fo csv /nh 2^>nul') do (
    wmic process where "ProcessId=%%~p" get CommandLine 2>nul | find "uvicorn" >nul 2>&1
    if not errorlevel 1 (
        taskkill /F /PID %%~p >nul 2>&1
        echo    Processo %%~p encerrado.
    )
)

:: Para o processo node que está rodando na porta 5173 (Vite dev server)
echo  [2/2] Encerrando Frontend (node / Vite)...
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| find "5173" ^| find "LISTENING"') do (
    if not "%%p"=="" (
        taskkill /F /PID %%p >nul 2>&1
        echo    Processo %%p encerrado (porta 5173).
    )
)

:: Remove o arquivo de PID/marcador
if exist "%~dp0mega-aps.pid" del /f /q "%~dp0mega-aps.pid" >nul 2>&1

echo.
echo  Mega APS encerrado.
echo.
