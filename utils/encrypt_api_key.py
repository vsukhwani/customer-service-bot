"""Utility script to encrypt your Groq API key in the .env file."""

import os
import sys
import re
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from utils.encryption import encrypt_api_key

def encrypt_env_api_key():
    """Encrypt the Groq API key in the .env file if it's not already encrypted."""
    # Load current .env
    env_path = Path('.env')
    load_dotenv(env_path)
    
    # Get current API key
    current_key = os.getenv("GROQ_API_KEY", "")
    
    # Skip if key is already encrypted or is the placeholder
    if current_key.startswith("ENCRYPTED:") or current_key == "your-groq-api-key-here":
        print("API key is already encrypted or is a placeholder. No changes made.")
        return
    
    # Encrypt the key
    encrypted_key = encrypt_api_key(current_key)
    
    # Read the .env file content
    with open(env_path, 'r') as file:
        env_content = file.read()
    
    # Replace the API key with the encrypted version
    updated_content = re.sub(
        r'GROQ_API_KEY=.*',
        f'GROQ_API_KEY={encrypted_key}',
        env_content
    )
    
    # Write the updated content back to the .env file
    with open(env_path, 'w') as file:
        file.write(updated_content)
    
    print("✅ Successfully encrypted your Groq API key in the .env file.")
    print("Your application will automatically decrypt it when needed.")

if __name__ == "__main__":
    encrypt_env_api_key()
