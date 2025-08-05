"""Utilities for encryption and secure handling of API keys."""

import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def generate_key_from_machine_id():
    """Generate a consistent encryption key based on machine-specific information.
    
    This generates a deterministic key based on machine info, so we don't need to store the key.
    """
    # Use Windows-specific machine ID for salt
    import subprocess
    try:
        # Get Windows machine GUID as salt
        result = subprocess.run(
            ["wmic", "csproduct", "get", "UUID"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        machine_id = result.stdout.strip().split("\n")[1].strip()
    except Exception:
        # Fallback if we can't get machine ID
        machine_id = os.getenv("COMPUTERNAME", "default-salt") + os.getenv("USERNAME", "")
    
    # Create a deterministic key from the machine ID
    salt = machine_id.encode()
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    
    # Use a simple passphrase mixed with machine ID
    passphrase = (f"customer-service-bot-{os.getenv('USERNAME', 'user')}").encode()
    key = base64.urlsafe_b64encode(kdf.derive(passphrase))
    return key

def encrypt_api_key(api_key):
    """Encrypt an API key using machine-specific encryption."""
    if not api_key or api_key == "your-groq-api-key-here":
        return api_key
        
    # Handle already encrypted keys (they start with "ENCRYPTED:")
    if api_key.startswith("ENCRYPTED:"):
        return api_key
    
    try:
        key = generate_key_from_machine_id()
        f = Fernet(key)
        encrypted_key = f.encrypt(api_key.encode())
        return f"ENCRYPTED:{encrypted_key.decode()}"
    except Exception as e:
        print(f"Warning: Could not encrypt API key: {e}")
        return api_key

def decrypt_api_key(encrypted_key):
    """Decrypt an API key that was encrypted with machine-specific encryption."""
    if not encrypted_key or encrypted_key == "your-groq-api-key-here":
        return encrypted_key
        
    # Only decrypt if it starts with our marker
    if not encrypted_key.startswith("ENCRYPTED:"):
        return encrypted_key
    
    try:
        # Remove the ENCRYPTED: prefix
        encrypted_data = encrypted_key[10:]
        key = generate_key_from_machine_id()
        f = Fernet(key)
        decrypted_key = f.decrypt(encrypted_data.encode()).decode()
        return decrypted_key
    except Exception as e:
        print(f"Warning: Could not decrypt API key: {e}")
        return "DECRYPTION_FAILED"
