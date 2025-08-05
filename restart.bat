@echo off
echo ==========================
echo Customer Service Bot Restart
echo ==========================

echo.
echo This script will:
echo 1. Run system diagnostics
echo 2. Restart the application with new provider settings
echo.

REM Check if provider switch is pending
python -c "import re; f=open('.env','r'); content=f.read(); f.close(); m=re.search(r'LLM_PROVIDER=(\w+)', content); provider=m.group(1) if m else 'unknown'; print(provider)" > temp.txt
set /p PROVIDER=<temp.txt
del temp.txt

echo Current provider (from .env): %PROVIDER%
echo.

echo Step 1: Running diagnostics...
python utils\diagnostics.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo WARNING: Diagnostics reported issues, but continuing with restart.
    echo You may need to fix the issues if the application doesn't work correctly.
    echo.
    pause
)

echo.
echo Step 2: Restarting application...
echo.

REM Provider-specific instructions
if "%PROVIDER%"=="ollama" (
    echo OLLAMA PROVIDER: Please ensure Ollama is running and models are downloaded
    echo You can download the required model with: ollama pull llama3.2
) else if "%PROVIDER%"=="groq" (
    echo GROQ PROVIDER: Please ensure your Groq API key is properly configured
)

echo.
echo Starting Streamlit server...
echo.
echo Press Ctrl+C to stop the application when done.
echo.
streamlit run app.py

echo.
echo Process completed. 
