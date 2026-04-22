@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1

:: ============================================================
::  Mega APS — Script de atualização automática
::  Uso: atualizar.bat <URL_DO_ZIP> [PID_DO_SERVIDOR]
::  Exemplo: atualizar.bat https://github.com/.../mega-aps.zip 1234
:: ============================================================

set "URL=%~1"
set "PID_SERVIDOR=%~2"
set "DIR=%~dp0"

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║        Mega APS — Atualizador            ║
echo  ╚══════════════════════════════════════════╝
echo.

if "%URL%"=="" (
    :: Tenta ler URL do arquivo update.url escrito pelo servidor
    if exist "%DIR%update.url" (
        set /p URL=<"%DIR%update.url"
    )
)

if "%URL%"=="" (
    echo [ERRO] Nenhuma URL de download fornecida.
    echo Use: atualizar.bat ^<URL_DO_ZIP^>
    pause
    exit /b 1
)

echo [1/6] URL de download: %URL%
echo.

:: Aguarda o servidor responder ao cliente que iniciou a atualização
echo [1/6] Aguardando encerramento gracioso do servidor ^(5s^)...
timeout /t 5 /nobreak >nul

:: Cria pasta temporária
set "TMP_DIR=%TEMP%\megaaps_update_%RANDOM%"
mkdir "%TMP_DIR%" >nul 2>&1

:: ---- Download ----
echo [2/6] Baixando atualização...
powershell -NoProfile -Command ^
    "try { Invoke-WebRequest -Uri '%URL%' -OutFile '%TMP_DIR%\update.zip' -UseBasicParsing; exit 0 } catch { Write-Host 'ERRO:' $_.Exception.Message; exit 1 }"

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERRO] Falha ao baixar a atualização. Verifique a URL e a conexão.
    rmdir /s /q "%TMP_DIR%" >nul 2>&1
    pause
    exit /b 1
)
echo        Download concluído: %TMP_DIR%\update.zip

:: ---- Extração ----
echo [3/6] Extraindo arquivos...
powershell -NoProfile -Command ^
    "Expand-Archive -Path '%TMP_DIR%\update.zip' -DestinationPath '%TMP_DIR%\extracted' -Force"

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERRO] Falha ao extrair o ZIP.
    rmdir /s /q "%TMP_DIR%" >nul 2>&1
    pause
    exit /b 1
)

:: Detecta se o ZIP tem uma subpasta raiz (padrão GitHub Releases)
set "SRC_DIR=%TMP_DIR%\extracted"
for /d %%i in ("%TMP_DIR%\extracted\*") do (
    :: Se houver exatamente uma pasta e não houver arquivos .py na raiz da extração,
    :: a subpasta é a raiz real do projeto
    if exist "%%i\requirements.txt" set "SRC_DIR=%%i"
)
echo        Origem: %SRC_DIR%

:: ---- Cópia dos arquivos ----
echo [4/6] Copiando arquivos ^(preservando .env e dados locais^)...

:: Copia tudo exceto arquivos de dados/config locais e artefatos
robocopy "%SRC_DIR%" "%DIR%" /E ^
    /XF .env ^
    /XF "licenca.*" ^
    /XF "*.cache" ^
    /XF "indicadores.cache.json" ^
    /XF "update.url" ^
    /XD "__pycache__" ^
    /XD "node_modules" ^
    /XD ".git" ^
    /XD "dist" ^
    /NFL /NDL /NJH /NJS /nc /ns /np >nul

:: Robocopy retorna 0-7 como sucesso (bit flags de arquivos copiados/ignorados)
if %ERRORLEVEL% gtr 7 (
    echo.
    echo [ERRO] Falha ao copiar arquivos ^(código %ERRORLEVEL%^).
    rmdir /s /q "%TMP_DIR%" >nul 2>&1
    pause
    exit /b 1
)
echo        Arquivos copiados com sucesso.

:: ---- Dependências Python ----
echo [5/6] Atualizando dependências Python...
cd /d "%DIR%"
pip install -r requirements.txt --quiet --disable-pip-version-check
if %ERRORLEVEL% neq 0 (
    echo [AVISO] pip install retornou erro. Verifique manualmente.
)

:: ---- Recompila MegaAPS.exe com PyArmor + PyInstaller ----
echo [6/7] Recompilando MegaAPS.exe (PyArmor + PyInstaller)...
cd /d "%DIR%"

python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 python -m pip install pyinstaller --quiet --disable-pip-version-check
python -m pip show pyarmor >nul 2>&1
if errorlevel 1 python -m pip install pyarmor --quiet --disable-pip-version-check

:: Ofusca com PyArmor
if exist "%DIR%build\armored" rmdir /s /q "%DIR%build\armored" >nul 2>&1
pyarmor gen --recursive -O "%DIR%build\armored" "%DIR%launcher.py" "%DIR%app" >nul 2>&1
if errorlevel 1 (
    echo [AVISO] PyArmor falhou — compilando sem ofuscacao...
    goto :compilar_exe_direto
)

:: Compila a partir do codigo ofuscado
if exist "%DIR%icone.ico" (
    pyinstaller --onefile --noconsole --name MegaAPS --icon "%DIR%icone.ico" --distpath "%DIR%" --workpath "%DIR%build\_pyinstaller" --specpath "%DIR%build\_pyinstaller" "%DIR%build\armored\launcher.py" >nul 2>&1
) else (
    pyinstaller --onefile --noconsole --name MegaAPS --distpath "%DIR%" --workpath "%DIR%build\_pyinstaller" --specpath "%DIR%build\_pyinstaller" "%DIR%build\armored\launcher.py" >nul 2>&1
)
goto :verificar_exe

:compilar_exe_direto
if exist "%DIR%icone.ico" (
    pyinstaller --onefile --noconsole --name MegaAPS --icon "%DIR%icone.ico" --distpath "%DIR%" --workpath "%DIR%build\_pyinstaller" --specpath "%DIR%build\_pyinstaller" "%DIR%launcher.py" >nul 2>&1
) else (
    pyinstaller --onefile --noconsole --name MegaAPS --distpath "%DIR%" --workpath "%DIR%build\_pyinstaller" --specpath "%DIR%build\_pyinstaller" "%DIR%launcher.py" >nul 2>&1
)

:verificar_exe
if errorlevel 1 (
    echo [AVISO] Recompilacao do exe retornou erro. O exe anterior sera mantido.
) else (
    echo        MegaAPS.exe recompilado com sucesso.
    if exist "%DIR%build\_pyinstaller" rmdir /s /q "%DIR%build\_pyinstaller" >nul 2>&1
    if exist "%DIR%build\armored" rmdir /s /q "%DIR%build\armored" >nul 2>&1
)

:: ---- Build do frontend ----
echo [7/7] Reconstruindo interface...
cd /d "%DIR%frontend"
if exist "package.json" (
    call npm install --silent 2>nul
    call npm run build 2>nul
    if %ERRORLEVEL% neq 0 (
        echo [AVISO] npm build retornou erro. Verifique manualmente.
    ) else (
        echo        Frontend reconstruído com sucesso.
    )
) else (
    echo [AVISO] pasta frontend não encontrada, pulando build.
)

:: ---- Limpeza ----
cd /d "%DIR%"
rmdir /s /q "%TMP_DIR%" >nul 2>&1
if exist "%DIR%update.url" del /f /q "%DIR%update.url" >nul 2>&1

:: ---- Reiniciar servidor ----
echo.
echo  Reiniciando servidor Mega APS...

:: Para o servidor atual se PID foi fornecido
if not "%PID_SERVIDOR%"=="" (
    taskkill /F /PID %PID_SERVIDOR% >nul 2>&1
    timeout /t 2 /nobreak >nul
)

:: Encerra processos nas portas 8080 e 5173 (caso ainda estejam rodando)
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| findstr ":8080 " ^| findstr "LISTENING"') do taskkill /F /PID %%p /T >nul 2>&1
for /f "tokens=5" %%p in ('netstat -ano 2^>nul ^| findstr ":5173 " ^| findstr "LISTENING"') do taskkill /F /PID %%p /T >nul 2>&1
timeout /t 2 /nobreak >nul

:: Remove flag de setup para forçar reverificacao de deps pelo novo exe
if exist "%DIR%.mega-setup-ok" del /f /q "%DIR%.mega-setup-ok" >nul 2>&1

:: Inicia com o novo MegaAPS.exe (silencioso, sem janela)
if exist "%DIR%MegaAPS.exe" (
    start "" "%DIR%MegaAPS.exe"
) else (
    start "Mega APS" cmd /k "cd /d \"%DIR%\" && call run.bat"
)

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║  ✓ Atualização concluída com sucesso!    ║
echo  ║    O servidor foi reiniciado.            ║
echo  ╚══════════════════════════════════════════╝
echo.
timeout /t 5 /nobreak >nul
exit /b 0
