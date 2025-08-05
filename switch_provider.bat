@echo off
echo =============================
echo Provider Switching Utility
echo =============================

echo Choose a provider:
echo 1. Groq (Cloud) - Recommended
echo 2. Ollama (Local)
echo.

set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    python utils\change_provider.py groq
) else if "%choice%"=="2" (
    python utils\change_provider.py ollama
) else (
    echo Invalid choice
    exit /b 1
)

echo.
echo Would you like to restart the application now?
set /p restart="Restart now? (y/n): "

if /i "%restart%"=="y" (
    echo.
    echo Restarting application...
    call restart.bat
) else (
    echo.
    echo Remember to restart the application manually for changes to take effect.
)

echo.
echo Process completed.
