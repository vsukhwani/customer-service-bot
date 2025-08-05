"""
Command-line utility to change the LLM provider for the customer service bot.
This script allows you to switch between Ollama and Groq providers without
manually editing the .env file.
"""

import os
import re
import sys
import argparse
from pathlib import Path

def update_env_provider(provider):
    """Update the LLM_PROVIDER in the .env file."""
    env_path = Path(".env")
    
    if not env_path.exists():
        print(f"Error: .env file not found in {os.getcwd()}")
        return False
    
    with open(env_path, "r") as f:
        content = f.read()
    
    # Check current provider
    provider_match = re.search(r'LLM_PROVIDER=(\w+)', content)
    current_provider = provider_match.group(1) if provider_match else "unknown"
    
    if current_provider == provider:
        print(f"Provider is already set to {provider}")
        return True
    
    # Update provider
    new_content = re.sub(
        r'LLM_PROVIDER=\w+', 
        f'LLM_PROVIDER={provider}',
        content
    )
    
    with open(env_path, "w") as f:
        f.write(new_content)
    
    print(f"Provider changed from {current_provider} to {provider}")
    return True

def main():
    """Main function to parse arguments and update provider."""
    parser = argparse.ArgumentParser(description="Change the LLM provider for the customer service bot")
    parser.add_argument("provider", choices=["groq", "ollama"], help="The provider to use (groq or ollama)")
    
    args = parser.parse_args()
    
    if update_env_provider(args.provider):
        print("\nProvider updated successfully!")
        print("You need to restart the application for changes to take effect.")
        print("\nRestart options:")
        print("1. Windows: restart.bat")
        print("2. PowerShell: .\\restart.ps1")
        print("3. Linux/Mac: ./restart.sh")
        print("4. Manual: python -m streamlit run app.py")
        
        # Provider-specific instructions
        print("\nAdditional setup:")
        if args.provider == "ollama":
            print("- Ensure Ollama is installed and running")
            print("- Make sure required models are downloaded:")
            print("  ollama pull llama3.2")
        else:  # groq
            print("- Ensure your Groq API key is set in the .env file")
            print("- Get an API key from: https://console.groq.com/keys")
    else:
        print("Failed to update provider")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
