@echo off
setlocal
echo.
echo  ============================================
echo   Mega APS — Status dos serviços
echo  ============================================
echo.

:: Verifica API na porta 8080
set "API_OK=0"
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| find "8080" ^| find "LISTENING"') do (
    if not "%%p"=="" set "API_OK=1"
)

:: Verifica Frontend na porta 5173
set "FRONT_OK=0"
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| find "5173" ^| find "LISTENING"') do (
    if not "%%p"=="" set "FRONT_OK=1"
)

if "%API_OK%"=="1" (
    echo   [✓] API Python   — http://localhost:8080   RODANDO
) else (
    echo   [✗] API Python   — porta 8080              PARADO
)

if "%FRONT_OK%"=="1" (
    echo   [✓] Frontend     — http://localhost:5173   RODANDO
) else (
    echo   [✗] Frontend     — porta 5173              PARADO
)

echo.

:: Mostra logs recentes se existirem
if exist "%~dp0logs\inicio.log" (
    echo  Últimas inicializações:
    powershell -NoProfile -Command "Get-Content '%~dp0logs\inicio.log' -Tail 5 | ForEach-Object { '   ' + $_ }"
    echo.
)

if "%API_OK%"=="1" if "%FRONT_OK%"=="1" (
    echo   Tudo rodando! Acesse: http://localhost:5173
) else (
    echo   Para iniciar: duplo-clique em iniciar.vbs
)

echo.
pause
