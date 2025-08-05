# Customer Service Bot Restart Script

Write-Host "=========================="
Write-Host "Customer Service Bot Restart"
Write-Host "=========================="
Write-Host ""

Write-Host "This script will:"
Write-Host "1. Run system diagnostics"
Write-Host "2. Restart the application with new provider settings"
Write-Host ""

# Check if provider switch is pending
$envContent = Get-Content ".env" -Raw
if ($envContent -match 'LLM_PROVIDER=(\w+)') {
    $provider = $matches[1]
}
else {
    $provider = "unknown"
}

Write-Host "Current provider (from .env): $provider" -ForegroundColor Cyan
Write-Host ""

Write-Host "Step 1: Running diagnostics..." -ForegroundColor Yellow
python utils\diagnostics.py
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "WARNING: Diagnostics reported issues, but continuing with restart." -ForegroundColor Yellow
    Write-Host "You may need to fix the issues if the application doesn't work correctly."
    Write-Host ""
    Pause
}

Write-Host ""
Write-Host "Step 2: Restarting application..." -ForegroundColor Green
Write-Host ""

# Provider-specific instructions
if ($provider -eq "ollama") {
    Write-Host "OLLAMA PROVIDER: Please ensure Ollama is running and models are downloaded" -ForegroundColor Cyan
    Write-Host "You can download the required model with: ollama pull llama3.2"
}
elseif ($provider -eq "groq") {
    Write-Host "GROQ PROVIDER: Please ensure your Groq API key is properly configured" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "Starting Streamlit server..."
Write-Host ""
Write-Host "Press Ctrl+C to stop the application when done."
Write-Host ""

streamlit run app.py

Write-Host ""
Write-Host "Process completed."
