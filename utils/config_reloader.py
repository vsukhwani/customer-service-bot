"""
Dynamic configuration reloader for the customer service chatbot.
This module provides functionality to dynamically reload settings from .env file
without requiring a full application restart.
"""

import os
import re
import logging
from pathlib import Path
import importlib
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

def reload_env_settings() -> Dict[str, Any]:
    """
    Reload environment variables from .env file directly.
    Returns a dictionary with the latest settings.
    """
    result = {
        "success": False,
        "provider": None,
        "error": None
    }
    
    try:
        env_path = Path(".env")
        if not env_path.exists():
            result["error"] = ".env file not found"
            return result
            
        with open(env_path, "r") as f:
            env_content = f.read()
        
        # Extract key settings using regex
        provider_match = re.search(r'LLM_PROVIDER=(\w+)', env_content)
        result["provider"] = provider_match.group(1) if provider_match else None
        
        if result["provider"] not in ["ollama", "groq"]:
            result["error"] = f"Invalid provider: {result['provider']}"
            return result
            
        # Extract other important settings
        model_pattern = rf'{result["provider"].upper()}_MODEL_NAME=([^\n]+)'
        model_match = re.search(model_pattern, env_content)
        result["model"] = model_match.group(1) if model_match else None
        
        # Temperature and max tokens
        temp_match = re.search(r'TEMPERATURE=([0-9.]+)', env_content)
        result["temperature"] = float(temp_match.group(1)) if temp_match else 0.7
        
        tokens_match = re.search(r'MAX_TOKENS=(\d+)', env_content)
        result["max_tokens"] = int(tokens_match.group(1)) if tokens_match else 1000
        
        # Try to reload settings module
        try:
            import config.settings
            importlib.reload(config.settings)
            result["settings_reloaded"] = True
        except Exception as e:
            logger.warning(f"Could not reload settings module: {e}")
            result["settings_reloaded"] = False
        
        result["success"] = True
        return result
        
    except Exception as e:
        logger.error(f"Error reloading settings: {e}")
        result["error"] = str(e)
        return result

def update_env_file(key: str, value: str) -> Dict[str, Any]:
    """
    Update a specific key in the .env file.
    Returns a dictionary with the operation result.
    """
    result = {
        "success": False,
        "error": None
    }
    
    try:
        env_path = Path(".env")
        if not env_path.exists():
            result["error"] = ".env file not found"
            return result
            
        with open(env_path, "r") as f:
            env_content = f.read()
        
        # Create pattern to match the key exactly
        pattern = re.compile(f'^{key}=.*$', re.MULTILINE)
        
        # Check if key exists
        if not pattern.search(env_content):
            result["error"] = f"Key {key} not found in .env file"
            return result
            
        # Replace the key with new value
        updated_content = pattern.sub(f'{key}={value}', env_content)
        
        # Write back to file
        with open(env_path, "w") as f:
            f.write(updated_content)
            
        result["success"] = True
        return result
        
    except Exception as e:
        logger.error(f"Error updating .env file: {e}")
        result["error"] = str(e)
        return result
