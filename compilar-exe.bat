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

:: Compila usando caminhos relativos (cd ja esta na pasta raiz do projeto)
if exist icone.ico (
    pyinstaller --onefile --noconsole --name MegaAPS --icon "%~dp0icone.ico" --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller launcher.py
) else (
    pyinstaller --onefile --noconsole --name MegaAPS --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller launcher.py
)

if errorlevel 1 (
    echo.
    echo  ERRO na compilacao. Veja a mensagem acima.
    pause
    exit /b 1
)

:: Limpa arquivos temporarios do PyInstaller
if exist build\_pyinstaller rmdir /s /q build\_pyinstaller >nul 2>&1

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
