#!/bin/bash

echo "=========================="
echo "Customer Service Bot Restart"
echo "=========================="
echo ""

echo "This script will:"
echo "1. Run system diagnostics"
echo "2. Restart the application with new provider settings"
echo ""

# Check if provider switch is pending
if grep -q "LLM_PROVIDER=" .env; then
    PROVIDER=$(grep "LLM_PROVIDER=" .env | cut -d= -f2)
else
    PROVIDER="unknown"
fi

echo "Current provider (from .env): $PROVIDER"
echo ""

echo "Step 1: Running diagnostics..."
python utils/diagnostics.py

if [ $? -ne 0 ]; then
    echo ""
    echo "WARNING: Diagnostics reported issues, but continuing with restart."
    echo "You may need to fix the issues if the application doesn't work correctly."
    echo ""
    read -p "Press Enter to continue..."
fi

echo ""
echo "Step 2: Restarting application..."
echo ""

# Provider-specific instructions
if [ "$PROVIDER" = "ollama" ]; then
    echo "OLLAMA PROVIDER: Please ensure Ollama is running and models are downloaded"
    echo "You can download the required model with: ollama pull llama3.2"
elif [ "$PROVIDER" = "groq" ]; then
    echo "GROQ PROVIDER: Please ensure your Groq API key is properly configured"
fi

echo ""
echo "Starting Streamlit server..."
echo ""
echo "Press Ctrl+C to stop the application when done."
echo ""

streamlit run app.py

echo ""
echo "Process completed."
