@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo.
echo ============================================================
echo   Mega APS -- Verificacao de dependencias
echo ============================================================
echo.

:: ----------------------------------------------------------------
:: 1. Python
:: ----------------------------------------------------------------
echo [1/4] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo      Python nao encontrado. Baixando instalador...
    curl -L -o "%TEMP%\python_installer.exe" "https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe"
    echo      Instalando Python 3.12 silenciosamente...
    "%TEMP%\python_installer.exe" /quiet InstallAllUsers=1 PrependPath=1 Include_pip=1
    del "%TEMP%\python_installer.exe"
    :: Recarrega PATH
    call refreshenv >nul 2>&1
    python --version >nul 2>&1
    if errorlevel 1 (
        echo.
        echo ERRO: Falha ao instalar Python.
        echo Acesse https://www.python.org/downloads/ e instale manualmente.
        pause
        exit /b 1
    )
    echo      Python instalado com sucesso!
) else (
    for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo      OK: %%v
)

:: ----------------------------------------------------------------
:: 2. Pip + dependencias Python
:: ----------------------------------------------------------------
echo [2/4] Verificando pacotes Python (requirements.txt)...
python -m pip install --upgrade pip --quiet
python -m pip install -r "%~dp0requirements.txt" --quiet
if errorlevel 1 (
    echo.
    echo ERRO: Falha ao instalar dependencias Python.
    echo Execute manualmente: pip install -r requirements.txt
    pause
    exit /b 1
)
echo      OK: Dependencias Python instaladas.

:: ----------------------------------------------------------------
:: 3. Node.js / npm
:: ----------------------------------------------------------------
echo [3/4] Verificando Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo      Node.js nao encontrado. Baixando instalador...
    curl -L -o "%TEMP%\node_installer.msi" "https://nodejs.org/dist/v22.14.0/node-v22.14.0-x64.msi"
    echo      Instalando Node.js 22 silenciosamente...
    msiexec /i "%TEMP%\node_installer.msi" /quiet /norestart
    del "%TEMP%\node_installer.msi"
    call refreshenv >nul 2>&1
    node --version >nul 2>&1
    if errorlevel 1 (
        echo.
        echo ERRO: Falha ao instalar Node.js.
        echo Acesse https://nodejs.org/ e instale manualmente.
        pause
        exit /b 1
    )
    echo      Node.js instalado com sucesso!
) else (
    for /f "tokens=*" %%v in ('node --version 2^>^&1') do echo      OK: Node.js %%v
)

:: ----------------------------------------------------------------
:: 4. npm install + build do frontend
:: ----------------------------------------------------------------
echo [4/4] Verificando dependencias do frontend...
cd /d "%~dp0frontend"
if not exist "node_modules\" (
    echo      node_modules ausente. Executando npm install...
    call npm install --no-fund --no-audit
    if errorlevel 1 (
        echo.
        echo ERRO: Falha no npm install.
        pause
        exit /b 1
    )
)
echo      Gerando build de producao do frontend...
call npm run build
if errorlevel 1 (
    echo.
    echo ERRO no build do frontend. Veja a mensagem acima.
    pause
    exit /b 1
)
echo      OK: Frontend compilado.

:: ----------------------------------------------------------------
:: Iniciando servicos
:: ----------------------------------------------------------------
cd /d "%~dp0"
echo.
echo ============================================================
echo   Iniciando Mega APS...
echo ============================================================
echo.

echo Iniciando API (porta 8080)...
start "Mega APS API" cmd /k "cd /d %~dp0 && python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8080"

timeout /t 3 /nobreak >nul

echo Iniciando Frontend (porta 5173)...
start "Mega APS Frontend" cmd /k "cd /d %~dp0frontend && npm run start"

timeout /t 3 /nobreak >nul

echo.
echo ============================================================
echo   Mega APS esta rodando!
echo   Frontend:  http://localhost:5173
echo   Rede:      http://%COMPUTERNAME%:5173
echo   API Docs:  http://localhost:8080/docs
echo ============================================================
echo.
echo Para parar: feche as duas janelas abertas.
echo.
pause
