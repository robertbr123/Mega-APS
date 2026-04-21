@echo off
setlocal
cd /d "%~dp0"

echo.
echo  Compilando MegaAPS.exe com PyInstaller...
echo.

:: Instala PyInstaller se necessario
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo  Instalando PyInstaller...
    python -m pip install pyinstaller --quiet
)

:: Compila — onefile, sem console, sem janela
:: --add-data nao e necessario pois o exe apenas spawna subprocessos
pyinstaller ^
    --onefile ^
    --noconsole ^
    --name "MegaAPS" ^
    --distpath "%~dp0" ^
    --workpath "%~dp0build\_pyinstaller" ^
    --specpath "%~dp0build\_pyinstaller" ^
    "%~dp0launcher.py"

if errorlevel 1 (
    echo.
    echo  ERRO na compilacao. Veja a mensagem acima.
    pause
    exit /b 1
)

:: Limpa arquivos temporarios do PyInstaller
if exist "%~dp0build\_pyinstaller" rmdir /s /q "%~dp0build\_pyinstaller" >nul 2>&1

echo.
echo  ============================================
echo   MegaAPS.exe gerado com sucesso!
echo   Localizacao: %~dp0MegaAPS.exe
echo.
echo   Duplo clique para iniciar o sistema.
echo   Use parar.bat para encerrar.
echo  ============================================
echo.
pause
