@echo off
REM Inicia a API do Mega APS
cd /d "%~dp0"
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8080 --reload
