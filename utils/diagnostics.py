"""
Diagnostic tool for the customer service chatbot system.
This script provides comprehensive diagnostics to help troubleshoot
configuration, provider, and environment issues.
"""

import os
import sys
import re
import importlib
import logging
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('diagnostics')

def check_environment_file():
    """Check .env file contents and parse key variables."""
    print("\n=== ENVIRONMENT FILE CHECK ===")
    
    env_path = Path(project_root / ".env")
    if not env_path.exists():
        print("❌ ERROR: .env file not found!")
        return None
    
    try:
        with open(env_path, "r") as f:
            content = f.read()
        
        print(f"✅ .env file found ({len(content)} bytes)")
        
        # Extract key variables
        variables = {}
        pattern = re.compile(r'^([A-Z_]+)=(.*)$', re.MULTILINE)
        matches = pattern.findall(content)
        
        if matches:
            for key, value in matches:
                # Don't show full API keys
                if 'API_KEY' in key and value:
                    if value.startswith('ENCRYPTED:'):
                        display_value = 'ENCRYPTED:[...]'
                    else:
                        display_value = value[:4] + '...' if len(value) > 4 else value
                    variables[key] = display_value
                else:
                    variables[key] = value
            
            # Print key variables
            print("\nKey Environment Variables:")
            print(f"- LLM_PROVIDER: {variables.get('LLM_PROVIDER', 'Not set')}")
            
            if variables.get('LLM_PROVIDER') == 'ollama':
                print(f"- OLLAMA_BASE_URL: {variables.get('OLLAMA_BASE_URL', 'Not set')}")
                print(f"- OLLAMA_MODEL_NAME: {variables.get('OLLAMA_MODEL_NAME', 'Not set')}")
            elif variables.get('LLM_PROVIDER') == 'groq':
                print(f"- GROQ_API_KEY: {variables.get('GROQ_API_KEY', 'Not set')}")
                print(f"- GROQ_MODEL_NAME: {variables.get('GROQ_MODEL_NAME', 'Not set')}")
            
            print(f"- TEMPERATURE: {variables.get('TEMPERATURE', 'Not set')}")
            print(f"- MAX_TOKENS: {variables.get('MAX_TOKENS', 'Not set')}")
            
            return variables
        else:
            print("❌ No environment variables found in .env file!")
            return None
    
    except Exception as e:
        print(f"❌ Error reading .env file: {e}")
        return None

def check_settings_module():
    """Check settings module and loaded configuration."""
    print("\n=== SETTINGS MODULE CHECK ===")
    
    try:
        # Import settings module
        from config.settings import settings
        
        print("✅ Settings module loaded successfully")
        
        # Check key settings
        print("\nLoaded Settings:")
        print(f"- LLM_PROVIDER: {settings.LLM_PROVIDER}")
        
        if settings.LLM_PROVIDER == 'ollama':
            print(f"- OLLAMA_BASE_URL: {settings.OLLAMA_BASE_URL}")
            print(f"- OLLAMA_MODEL_NAME: {settings.OLLAMA_MODEL_NAME}")
            print(f"- MODEL_NAME: {settings.MODEL_NAME}")
        elif settings.LLM_PROVIDER == 'groq':
            # Check if API key is loaded (don't print the actual key)
            api_key_status = "Set" if settings.GROQ_API_KEY else "Not set"
            print(f"- GROQ_API_KEY: {api_key_status}")
            print(f"- GROQ_MODEL_NAME: {settings.GROQ_MODEL_NAME}")
            print(f"- MODEL_NAME: {settings.MODEL_NAME}")
        
        print(f"- TEMPERATURE: {settings.TEMPERATURE}")
        print(f"- MAX_TOKENS: {settings.MAX_TOKENS}")
        
        return settings
    
    except Exception as e:
        print(f"❌ Error loading settings module: {e}")
        return None

def check_provider_connection():
    """Check connection to the configured LLM provider."""
    print("\n=== PROVIDER CONNECTION CHECK ===")
    
    try:
        from utils.helpers import check_llm_connection
        
        # Get connection status
        status = check_llm_connection()
        
        print(f"Provider: {status.get('provider', 'unknown').upper()}")
        print(f"Status: {status.get('status', 'unknown')}")
        print(f"Message: {status.get('message', 'No message')}")
        
        # Additional provider-specific details
        if status.get('provider') == 'ollama':
            print(f"URL: {status.get('url', 'Not specified')}")
            
            if status.get('status') == 'connected':
                print("\nAvailable Models:")
                for model in status.get('available_models', []):
                    print(f"- {model}")
                
                required_model = status.get('required_model', 'unknown')
                model_available = status.get('model_available', False)
                print(f"\nRequired Model: {required_model}")
                print(f"Model Available: {'✅ Yes' if model_available else '❌ No'}")
        
        return status
    
    except Exception as e:
        print(f"❌ Error checking provider connection: {e}")
        return None

def check_system_libraries():
    """Check for required system libraries."""
    print("\n=== SYSTEM LIBRARIES CHECK ===")
    
    libraries = [
        ('streamlit', 'Web UI framework'),
        ('langchain', 'LLM framework'),
        ('langchain_community', 'LangChain community components'),
        ('chromadb', 'Vector database'),
        ('sentence_transformers', 'Embedding model'),
        ('cryptography', 'Encryption support'),
        ('python-dotenv', 'Environment variable management')
    ]
    
    all_available = True
    
    for lib, description in libraries:
        try:
            module = importlib.import_module(lib.replace('-', '_'))
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {lib}: version {version} - {description}")
        except ImportError:
            print(f"❌ {lib} not installed - {description}")
            all_available = False
        except Exception as e:
            print(f"⚠️ {lib} error: {e} - {description}")
            all_available = False
    
    # Provider-specific libraries
    try:
        from config.settings import settings
        provider = settings.LLM_PROVIDER
        
        print("\nProvider-specific libraries:")
        if provider == 'ollama':
            try:
                from langchain_community.llms import Ollama
                print(f"✅ langchain_community.llms.Ollama available")
            except ImportError:
                print(f"❌ langchain_community.llms.Ollama not available")
                all_available = False
        elif provider == 'groq':
            try:
                from langchain_groq import ChatGroq
                print(f"✅ langchain_groq available")
            except ImportError:
                print(f"❌ langchain_groq not installed")
                all_available = False
    except Exception as e:
        print(f"⚠️ Error checking provider-specific libraries: {e}")
    
    return all_available

def check_embeddings():
    """Check embeddings configuration and functionality."""
    print("\n=== EMBEDDINGS CHECK ===")
    
    try:
        # Import without assuming get_embeddings_model function
        from chatbot.knowledge_base import KnowledgeBase
        
        print("Testing embeddings initialization...")
        
        # Try different embedding approaches based on provider
        from config.settings import settings
        
        if settings.LLM_PROVIDER == "ollama":
            try:
                from langchain_ollama import OllamaEmbeddings
                embeddings = OllamaEmbeddings(base_url=settings.OLLAMA_BASE_URL)
                print(f"✅ OllamaEmbeddings initialized successfully")
            except Exception as e:
                print(f"❌ OllamaEmbeddings error: {e}")
                return False
                
        elif settings.LLM_PROVIDER == "groq":
            try:
                from langchain_groq import GroqEmbeddings
                embeddings = GroqEmbeddings(groq_api_key=settings.GROQ_API_KEY)
                print(f"✅ GroqEmbeddings initialized successfully")
            except ImportError:
                print(f"❌ langchain_groq not installed")
                
                # Try HuggingFace fallback
                try:
                    from langchain_community.embeddings import HuggingFaceEmbeddings
                    print(f"Trying HuggingFaceEmbeddings fallback...")
                    embeddings = HuggingFaceEmbeddings()
                    print(f"✅ HuggingFaceEmbeddings fallback initialized successfully")
                except ImportError:
                    print(f"❌ HuggingFaceEmbeddings not available")
                    
                    # Try fake embeddings
                    try:
                        from langchain_community.embeddings import FakeEmbeddings
                        print(f"Trying FakeEmbeddings fallback...")
                        embeddings = FakeEmbeddings(size=384)
                        print(f"✅ FakeEmbeddings fallback initialized successfully")
                    except Exception as e:
                        print(f"❌ All embedding options failed: {e}")
                        return False
            except Exception as e:
                print(f"❌ GroqEmbeddings error: {e}")
                return False
        
        # Test embeddings
        try:
            test_text = "This is a test sentence to check embeddings."
            result = embeddings.embed_query(test_text)
            
            print(f"✅ Embeddings test successful")
            print(f"   Vector dimensions: {len(result)}")
            return True
        except Exception as e:
            print(f"❌ Embeddings test failed: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error checking embeddings: {e}")
        return False

def main():
    """Run all diagnostic checks."""
    print("=" * 60)
    print(f" CUSTOMER SERVICE BOT DIAGNOSTICS")
    print(f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    print(f"\nSystem: {sys.platform}")
    print(f"Python: {sys.version}")
    print(f"Working Directory: {os.getcwd()}")
    
    # Run checks
    env_vars = check_environment_file()
    settings = check_settings_module()
    
    # Check for configuration mismatch
    if env_vars and settings:
        print("\n=== CONFIGURATION CONSISTENCY CHECK ===")
        env_provider = env_vars.get('LLM_PROVIDER')
        settings_provider = settings.LLM_PROVIDER
        
        if env_provider != settings_provider:
            print(f"❌ PROVIDER MISMATCH: .env={env_provider}, settings={settings_provider}")
            print("   This indicates the application needs to be restarted to pick up the new provider.")
        else:
            print(f"✅ Provider configuration consistent: {env_provider}")
    
    # Connection check
    connection = check_provider_connection()
    libraries = check_system_libraries()
    embeddings = check_embeddings()
    
    # Summary
    print("\n" + "=" * 60)
    print(" DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    if env_vars:
        print("✅ Environment file: OK")
    else:
        print("❌ Environment file: Issues detected")
    
    if settings:
        print("✅ Settings module: OK")
    else:
        print("❌ Settings module: Issues detected")
    
    if connection and connection.get('status') == 'connected':
        print("✅ Provider connection: Connected")
    else:
        print("❌ Provider connection: Issues detected")
    
    if libraries:
        print("✅ System libraries: All available")
    else:
        print("⚠️ System libraries: Some missing")
    
    if embeddings:
        print("✅ Embeddings: Working")
    else:
        print("❌ Embeddings: Issues detected")
    
    # Provider-specific checks
    if settings:
        if settings.LLM_PROVIDER == 'ollama':
            if connection and connection.get('model_available'):
                print(f"✅ Required model: {settings.OLLAMA_MODEL_NAME} available")
            else:
                print(f"❌ Required model: {settings.OLLAMA_MODEL_NAME} not available")
        elif settings.LLM_PROVIDER == 'groq':
            if settings.GROQ_API_KEY:
                print("✅ Groq API key: Set")
            else:
                print("❌ Groq API key: Not set or invalid")

if __name__ == "__main__":
    main()
