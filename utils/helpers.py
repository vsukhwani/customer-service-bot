"""Helper functions and utilities for the customer service chatbot."""

import re
import logging
import requests
from typing import Dict, Any, Optional
from datetime import datetime

from config.settings import settings

logger = logging.getLogger(__name__)

def check_llm_connection() -> Dict[str, Any]:
    """Check if the configured LLM provider is running and accessible."""
    if settings.LLM_PROVIDER == "ollama":
        return check_ollama_connection()
    elif settings.LLM_PROVIDER == "groq":
        return check_groq_connection()
    else:
        return {
            "status": "error",
            "message": f"Unsupported LLM provider: {settings.LLM_PROVIDER}"
        }

def check_ollama_connection() -> Dict[str, Any]:
    """Check if Ollama is running and accessible."""
    try:
        response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=10)
        
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model.get("name", "") for model in models]
            
            # Check if the required model is available
            model_available = any(settings.OLLAMA_MODEL_NAME in name for name in model_names)
            
            return {
                "status": "connected",
                "url": settings.OLLAMA_BASE_URL,
                "available_models": model_names,
                "required_model": settings.OLLAMA_MODEL_NAME,
                "model_available": model_available,
                "message": "Ollama is running and accessible",
                "provider": "ollama"
            }
        else:
            return {
                "status": "error",
                "url": settings.OLLAMA_BASE_URL,
                "message": f"Ollama responded with status code: {response.status_code}",
                "provider": "ollama"
            }
            
    except requests.exceptions.ConnectionError:
        return {
            "status": "disconnected",
            "url": settings.OLLAMA_BASE_URL,
            "message": "Cannot connect to Ollama. Please ensure Ollama is running.",
            "provider": "ollama"
        }
    except requests.exceptions.Timeout:
        return {
            "status": "timeout",
            "url": settings.OLLAMA_BASE_URL,
            "message": "Connection to Ollama timed out.",
            "provider": "ollama"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": settings.OLLAMA_BASE_URL,
            "message": f"Error connecting to Ollama: {str(e)}",
            "provider": "ollama"
        }

def check_groq_connection() -> Dict[str, Any]:
    """Check if Groq API is accessible with the provided API key."""
    try:
        if not settings.GROQ_API_KEY:
            return {
                "status": "error",
                "message": "Groq API key is not configured",
                "provider": "groq"
            }
        
        # Try to validate Groq API key with a minimal request
        try:
            from langchain_groq import ChatGroq
            
            # Just initialize the model to check API key validity
            ChatGroq(temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name=settings.GROQ_MODEL_NAME)
            
            return {
                "status": "connected",
                "model": settings.GROQ_MODEL_NAME,
                "model_available": True,
                "message": "Groq API connection successful",
                "provider": "groq"
            }
        except ImportError:
            return {
                "status": "error",
                "message": "langchain_groq package not installed. Run 'pip install langchain-groq'",
                "provider": "groq"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error validating Groq API: {str(e)}",
                "provider": "groq"
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Unexpected error checking Groq connection: {str(e)}",
            "provider": "groq"
        }

def sanitize_input(user_input: str) -> str:
    """Sanitize user input to prevent potential issues."""
    if not isinstance(user_input, str):
        return ""
    
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', user_input.strip())
    
    # Limit length to prevent extremely long inputs
    max_length = 2000
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."
        logger.warning(f"User input truncated to {max_length} characters")
    
    # Remove potentially problematic characters (optional)
    # sanitized = re.sub(r'[^\w\s\.\,\?\!\-\(\)]', '', sanitized)
    
    return sanitized

def format_response(response: str) -> str:
    """Format the bot response for better presentation."""
    if not isinstance(response, str):
        return ""
    
    # Clean up excessive whitespace
    formatted = re.sub(r'\n\s*\n\s*\n', '\n\n', response)
    formatted = re.sub(r' +', ' ', formatted)
    
    # Ensure proper sentence spacing
    formatted = re.sub(r'\.(?=[A-Z])', '. ', formatted)
    
    return formatted.strip()

def log_conversation_event(event_type: str, session_id: str, details: Dict[str, Any] = None) -> None:
    """Log conversation events for monitoring and analytics."""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "event_type": event_type,
        "session_id": session_id,
        "details": details or {}
    }
    
    # Log the entry
    logger.info(f"Conversation event: {event_type} - Session: {session_id}")
    logger.debug(f"Event details: {details}")
    
    # Here you could also send the log entry to a database or analytics service
    
def get_system_status() -> Dict[str, Any]:
    """Get the status of all system components."""
    status = {
        "timestamp": datetime.now().isoformat()
    }
    
    # Add environment file information (direct reading)
    try:
        with open('.env', 'r') as f:
            env_content = f.read()
            # Extract provider directly from file
            import re
            provider_match = re.search(r'LLM_PROVIDER=(\w+)', env_content)
            env_provider = provider_match.group(1) if provider_match else None
            
            status["env_file"] = {
                "provider": env_provider,
                "settings_provider": settings.LLM_PROVIDER,
                "match": env_provider == settings.LLM_PROVIDER
            }
    except Exception as e:
        status["env_file"] = {
            "error": str(e),
            "settings_provider": settings.LLM_PROVIDER
        }
    
    # Check LLM status based on provider
    if settings.LLM_PROVIDER == "ollama":
        status["ollama"] = check_ollama_connection()
        status["llm"] = status["ollama"]
    elif settings.LLM_PROVIDER == "groq":
        status["groq"] = check_groq_connection()
        status["llm"] = status["groq"]
    else:
        status["llm"] = {
            "status": "error",
            "message": f"Unsupported LLM provider: {settings.LLM_PROVIDER}",
            "provider": settings.LLM_PROVIDER
        }
    
    # Add settings info
    status["settings"] = {
        "provider": settings.LLM_PROVIDER,
        "model": settings.MODEL_NAME,
        "temperature": settings.TEMPERATURE,
        "max_tokens": settings.MAX_TOKENS
    }
    
    return status

def validate_session_id(session_id: str) -> bool:
    """Validate that a session ID has the correct format."""
    if not isinstance(session_id, str):
        return False
    
    # Check if session ID matches expected pattern
    pattern = r'^session_\d{8}_\d{6}$'
    return bool(re.match(pattern, session_id))

def extract_keywords(text: str) -> list:
    """Extract keywords from text for better understanding."""
    if not isinstance(text, str):
        return []
    
    # Simple keyword extraction (can be enhanced with NLP libraries)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    # Remove common stop words
    stop_words = {
        'the', 'and', 'but', 'for', 'are', 'you', 'can', 'have', 'that', 
        'this', 'with', 'was', 'will', 'from', 'they', 'know', 'want',
        'been', 'good', 'much', 'some', 'time', 'very', 'when', 'come',
        'here', 'just', 'like', 'long', 'make', 'many', 'over', 'such',
        'take', 'than', 'them', 'well', 'were', 'what', 'year'
    }
    
    keywords = [word for word in words if word not in stop_words]
    
    # Return unique keywords
    return list(set(keywords))

def calculate_response_time(start_time: datetime, end_time: datetime = None) -> float:
    """Calculate response time in seconds."""
    if end_time is None:
        end_time = datetime.now()
    
    delta = end_time - start_time
    return delta.total_seconds()

def create_error_response(error_message: str, session_id: str = None) -> Dict[str, Any]:
    """Create a standardized error response."""
    return {
        "response": "I apologize, but I'm experiencing technical difficulties. Please try again in a moment or contact our support team for assistance.",
        "error": error_message,
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "status": "error"
    }
