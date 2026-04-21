@echo off
:: Inicia o Mega APS em background (sem janelas) via VBScript
:: Para encerrar, use: parar.bat
wscript.exe //nologo "%~dp0iniciar.vbs"
