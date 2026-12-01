@echo off
setlocal
cd /d "%~dp0"
set MODEL=gemma3:4b
if exist .env for /f "tokens=1,2 delims==" %%a in (.env) do if /i "%%a"=="EMILY_MODEL" set MODEL=%%b

where python >nul 2>nul || (echo Python is not installed. Get it from https://www.python.org/downloads/ & pause & exit /b)
where ollama >nul 2>nul || (echo Ollama is not installed. Opening the download page... & start https://ollama.com/download & pause & exit /b)

if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt

echo Checking AI model %MODEL% (downloads once, about 3 GB, needs internet only this one time)...
ollama list | findstr /i /c:"%MODEL%" >nul || ollama pull %MODEL%

set EMILY_MODEL=%MODEL%
python app.py
pause
