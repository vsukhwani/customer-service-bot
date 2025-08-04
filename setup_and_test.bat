@echo off
echo.
echo ===================================================
echo   Customer Service Chatbot - Setup and Test
echo ===================================================
echo.

echo Step 1: Checking environment...
python --version
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo.
echo Step 2: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Warning: Some dependencies may not have installed correctly.
    echo Continuing with setup...
)

echo.
echo Step 3: Setting up environment...
copy .env.example .env
if not exist .env (
    echo Error creating .env file.
    pause
    exit /b 1
)
echo Environment file created successfully.

echo.
echo Step 4: Checking Ollama installation...
echo Please ensure Ollama is installed and running.
echo You can download it from https://ollama.ai/download
echo.
echo Press any key to continue...
pause > nul

echo.
echo Step 5: Setting up knowledge base...
python setup_knowledge_base.py
if errorlevel 1 (
    echo Error setting up knowledge base.
    echo Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo Step 6: Running system tests...
python test_chatbot.py
if errorlevel 1 (
    echo Some tests failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ===================================================
echo All setup and tests completed successfully!
echo.
echo To start the chatbot:
echo   streamlit run app.py
echo.
echo Access in your browser at: http://localhost:8501
echo ===================================================
echo.

pause
