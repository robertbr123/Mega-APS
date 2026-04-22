@echo off
setlocal
cd /d "%~dp0"

echo.
echo  Compilando MegaAPS.exe com PyInstaller + PyArmor...
echo.

:: Instala PyInstaller se necessario
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo  Instalando PyInstaller...
    python -m pip install pyinstaller --quiet
)

:: Instala PyArmor se necessario
python -m pip show pyarmor >nul 2>&1
if errorlevel 1 (
    echo  Instalando PyArmor...
    python -m pip install pyarmor --quiet
)

:: Ofusca o codigo Python com PyArmor
echo  Ofuscando codigo com PyArmor...
if exist build\armored rmdir /s /q build\armored >nul 2>&1
pyarmor gen --recursive -O build\armored launcher.py app

if errorlevel 1 (
    echo  AVISO: PyArmor falhou - compilando sem ofuscacao...
    goto :compilar_direto
)

:: Copia arquivos nao-Python necessarios para a pasta ofuscada
echo  Copiando recursos para pasta ofuscada...
if not exist build\armored\app mkdir build\armored\app
xcopy /s /q /y app build\armored\app\ >nul 2>&1

:: Compila com codigo ofuscado
echo  Compilando com PyInstaller (codigo ofuscado)...
if exist icone.ico (
    pyinstaller --onefile --noconsole --name MegaAPS --icon "%~dp0icone.ico" --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller --hidden-import ctypes --hidden-import ctypes.wintypes --hidden-import subprocess --hidden-import webbrowser --hidden-import winreg build\armored\launcher.py
) else (
    pyinstaller --onefile --noconsole --name MegaAPS --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller --hidden-import ctypes --hidden-import ctypes.wintypes --hidden-import subprocess --hidden-import webbrowser --hidden-import winreg build\armored\launcher.py
)
goto :verificar

:compilar_direto
:: Compila sem ofuscacao (fallback)
echo  Compilando com PyInstaller (sem ofuscacao)...
if exist icone.ico (
    pyinstaller --onefile --noconsole --name MegaAPS --icon "%~dp0icone.ico" --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller --hidden-import ctypes --hidden-import ctypes.wintypes --hidden-import subprocess --hidden-import webbrowser --hidden-import winreg launcher.py
) else (
    pyinstaller --onefile --noconsole --name MegaAPS --distpath . --workpath build\_pyinstaller --specpath build\_pyinstaller --hidden-import ctypes --hidden-import ctypes.wintypes --hidden-import subprocess --hidden-import webbrowser --hidden-import winreg launcher.py
)

:verificar
if errorlevel 1 (
    echo.
    echo  ERRO na compilacao. Veja a mensagem acima.
    pause
    exit /b 1
)

:: Limpa arquivos temporarios
if exist build\_pyinstaller rmdir /s /q build\_pyinstaller >nul 2>&1
if exist build\armored rmdir /s /q build\armored >nul 2>&1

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
