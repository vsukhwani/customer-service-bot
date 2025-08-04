@echo off
echo Customer Service Chatbot Setup
echo ==============================

echo Checking Python installation...
python --version
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo.
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Setup complete! 
echo.
echo Next steps:
echo 1. Install Ollama from https://ollama.ai/download
echo 2. Run: ollama pull llama3.2
echo 3. Run: ollama pull nomic-embed-text
echo 4. Run: python setup_knowledge_base.py
echo 5. Run: streamlit run app.py
echo.
pause
