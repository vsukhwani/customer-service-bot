# PowerShell script for setting up and testing the Customer Service Chatbot

Write-Host "`n===================================================
   Customer Service Chatbot - Setup and Test
===================================================" -ForegroundColor Cyan

# Step 1: Check Python installation
Write-Host "`nStep 1: Checking environment..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "Python is installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Python not found. Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}

# Step 2: Install dependencies
Write-Host "`nStep 2: Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: Some dependencies may not have installed correctly." -ForegroundColor Yellow
    Write-Host "Continuing with setup..." -ForegroundColor Yellow
}

# Step 3: Set up environment
Write-Host "`nStep 3: Setting up environment..." -ForegroundColor Yellow
Copy-Item .env.example -Destination .env -Force
if (!(Test-Path .env)) {
    Write-Host "Error creating .env file." -ForegroundColor Red
    exit 1
}
Write-Host "Environment file created successfully." -ForegroundColor Green

# Step 4: Check Ollama installation
Write-Host "`nStep 4: Checking Ollama installation..." -ForegroundColor Yellow
Write-Host "Please ensure Ollama is installed and running."
Write-Host "You can download it from https://ollama.ai/download" -ForegroundColor Cyan
Write-Host "`nPress any key to continue..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Step 5: Set up knowledge base
Write-Host "`nStep 5: Setting up knowledge base..." -ForegroundColor Yellow
python setup_knowledge_base.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error setting up knowledge base." -ForegroundColor Red
    Write-Host "Please check the error messages above." -ForegroundColor Red
    exit 1
}

# Step 6: Run system tests
Write-Host "`nStep 6: Running system tests..." -ForegroundColor Yellow
python test_chatbot.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Some tests failed. Please check the error messages above." -ForegroundColor Red
    exit 1
}

# Summary
Write-Host "`n===================================================" -ForegroundColor Green
Write-Host "All setup and tests completed successfully!" -ForegroundColor Green
Write-Host "`nTo start the chatbot:"
Write-Host "  streamlit run app.py" -ForegroundColor Cyan
Write-Host "`nAccess in your browser at: http://localhost:8501" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Green

Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
