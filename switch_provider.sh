#!/bin/bash

echo "============================="
echo "Provider Switching Utility"
echo "============================="
echo ""

echo "Choose a provider:"
echo "1. Groq (Cloud) - Recommended"
echo "2. Ollama (Local)"
echo ""

read -p "Enter your choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    python utils/change_provider.py groq
elif [ "$choice" = "2" ]; then
    python utils/change_provider.py ollama
else
    echo "Invalid choice"
    exit 1
fi

echo ""
read -p "Would you like to restart the application now? (y/n): " restart

if [ "$restart" = "y" ] || [ "$restart" = "Y" ]; then
    echo ""
    echo "Restarting application..."
    bash ./restart.sh
else
    echo ""
    echo "Remember to restart the application manually for changes to take effect."
fi

echo ""
echo "Process completed."
