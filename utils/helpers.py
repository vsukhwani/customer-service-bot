"""Helper functions and utilities for the customer service chatbot."""

import re
import logging
import requests
from typing import Dict, Any, Optional
from datetime import datetime

from config.settings import settings

logger = logging.getLogger(__name__)

def check_ollama_connection() -> Dict[str, Any]:
    """Check if Ollama is running and accessible."""
    try:
        response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=10)
        
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model.get("name", "") for model in models]
            
            # Check if the required model is available
            model_available = any(settings.MODEL_NAME in name for name in model_names)
            
            return {
                "status": "connected",
                "url": settings.OLLAMA_BASE_URL,
                "available_models": model_names,
                "required_model": settings.MODEL_NAME,
                "model_available": model_available,
                "message": "Ollama is running and accessible"
            }
        else:
            return {
                "status": "error",
                "url": settings.OLLAMA_BASE_URL,
                "message": f"Ollama responded with status code: {response.status_code}"
            }
            
    except requests.exceptions.ConnectionError:
        return {
            "status": "disconnected",
            "url": settings.OLLAMA_BASE_URL,
            "message": "Cannot connect to Ollama. Please ensure Ollama is running."
        }
    except requests.exceptions.Timeout:
        return {
            "status": "timeout",
            "url": settings.OLLAMA_BASE_URL,
            "message": "Connection to Ollama timed out."
        }
    except Exception as e:
        return {
            "status": "error",
            "url": settings.OLLAMA_BASE_URL,
            "message": f"Error connecting to Ollama: {str(e)}"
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
    
    logger.info(f"Conversation Event: {log_entry}")

def validate_session_id(session_id: str) -> bool:
    """Validate that a session ID has the correct format."""
    if not isinstance(session_id, str):
        return False
    
    # Check if session ID matches expected pattern
    pattern = r'^session_\d{8}_\d{6}$'
    return bool(re.match(pattern, session_id))

def get_system_status() -> Dict[str, Any]:
    """Get comprehensive system status information."""
    status = {
        "timestamp": datetime.now().isoformat(),
        "ollama": check_ollama_connection(),
        "settings": {
            "model_name": settings.MODEL_NAME,
            "temperature": settings.TEMPERATURE,
            "max_tokens": settings.MAX_TOKENS,
            "max_conversation_length": settings.MAX_CONVERSATION_LENGTH
        }
    }
    
    return status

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
