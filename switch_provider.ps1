# Provider Switching Utility

Write-Host "============================="
Write-Host "Provider Switching Utility"
Write-Host "============================="
Write-Host ""

Write-Host "Choose a provider:"
Write-Host "1. Groq (Cloud) - Recommended"
Write-Host "2. Ollama (Local)"
Write-Host ""

$choice = Read-Host "Enter your choice (1 or 2)"

if ($choice -eq "1") {
    python utils\change_provider.py groq
}
elseif ($choice -eq "2") {
    python utils\change_provider.py ollama
}
else {
    Write-Host "Invalid choice" -ForegroundColor Red
    exit 1
}

Write-Host ""
$restart = Read-Host "Would you like to restart the application now? (y/n)"

if ($restart -eq "y" -or $restart -eq "Y") {
    Write-Host ""
    Write-Host "Restarting application..." -ForegroundColor Green
    & .\restart.ps1
}
else {
    Write-Host ""
    Write-Host "Remember to restart the application manually for changes to take effect." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Process completed."
