"""Configuration settings for the customer service chatbot."""

import os
import logging
import importlib.util
from typing import Optional, Literal
from dotenv import load_dotenv

# Check if encryption module is available without importing it directly
# (This avoids circular imports)
encryption_spec = importlib.util.find_spec("utils.encryption")
ENCRYPTION_AVAILABLE = encryption_spec is not None

# Define decryption function
if ENCRYPTION_AVAILABLE:
    # Import only when needed to avoid circular imports
    from utils.encryption import decrypt_api_key
else:
    # Define a simple passthrough function if encryption is not available
    def decrypt_api_key(key):
        """Passthrough function when encryption is not available."""
        if isinstance(key, str) and key.startswith("ENCRYPTED:"):
            logging.warning("Encrypted API key found but encryption module not available.")
            return ""
        return key

# Load environment variables
load_dotenv()

class Settings:
    """Application settings loaded from environment variables."""
    
    # LLM Provider
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")  # "groq" (default) or "ollama"
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL_NAME: str = os.getenv("OLLAMA_MODEL_NAME", "llama3.2")
    
    # Groq Configuration - decrypt the API key if it's encrypted
    _encrypted_groq_key: str = os.getenv("GROQ_API_KEY", "")
    GROQ_API_KEY: str = decrypt_api_key(_encrypted_groq_key)
    GROQ_MODEL_NAME: str = os.getenv("GROQ_MODEL_NAME", "llama-3.1-8b-instant")
    
    # Common LLM Configuration
    MODEL_NAME: str = OLLAMA_MODEL_NAME if LLM_PROVIDER == "ollama" else GROQ_MODEL_NAME
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1000"))
    
    # Vector Database Configuration
    VECTOR_DB_PATH: str = os.getenv("VECTOR_DB_PATH", "./data/chroma_db")
    COLLECTION_NAME: str = "customer_service_kb"
    
    # Conversation Configuration
    MAX_CONVERSATION_LENGTH: int = int(os.getenv("MAX_CONVERSATION_LENGTH", "10"))
    
    # Company Configuration
    COMPANY_NAME: str = os.getenv("COMPANY_NAME", "Your Company")
    
    # Streamlit Configuration
    STREAMLIT_SERVER_PORT: int = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS: str = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Data Paths
    KNOWLEDGE_DATA_PATH: str = "./data/knowledge"
    CONVERSATIONS_PATH: str = "./data/conversations"
    
    @classmethod
    def validate(cls) -> dict:
        """Validate that required settings are properly configured."""
        result = {
            "status": "error",
            "message": "Configuration validation failed",
            "provider": cls.LLM_PROVIDER
        }
        
        try:
            if cls.LLM_PROVIDER == "ollama":
                # Check if Ollama URL is accessible
                import requests
                response = requests.get(f"{cls.OLLAMA_BASE_URL}/api/tags", timeout=5)
                if response.status_code == 200:
                    result["status"] = "connected"
                    result["message"] = "Ollama is running"
                    # Check if model exists
                    models = response.json().get("models", [])
                    result["available_models"] = [m.get("name") for m in models]
                    result["model_available"] = cls.OLLAMA_MODEL_NAME in result["available_models"]
                else:
                    result["message"] = f"Ollama returned status code {response.status_code}"
            elif cls.LLM_PROVIDER == "groq":
                # Check Groq API key
                if not cls.GROQ_API_KEY:
                    result["message"] = "Groq API key not provided"
                    return result
                
                # Try to validate Groq API key
                try:
                    from langchain_groq import ChatGroq
                    ChatGroq(temperature=0, groq_api_key=cls.GROQ_API_KEY, model_name=cls.GROQ_MODEL_NAME)
                    result["status"] = "connected"
                    result["message"] = "Groq API is available"
                    result["model_available"] = True
                except Exception as e:
                    result["message"] = f"Groq API validation failed: {str(e)}"
            else:
                result["message"] = f"Unknown LLM provider: {cls.LLM_PROVIDER}"
                
            return result
        except Exception as e:
            result["message"] = f"Validation error: {str(e)}"
            return result

# Create global settings instance
settings = Settings()
