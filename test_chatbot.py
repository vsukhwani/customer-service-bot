"""
Test script for the customer service chatbot
This script will:
1. Verify Python environment
2. Check Ollama installation and connectivity
3. Test the knowledge base setup
4. Test basic conversation with the chatbot
"""

import os
import sys
import subprocess
import requests
import time
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()
print(f"Project root: {PROJECT_ROOT}")

# Add the project root to the Python path
sys.path.insert(0, str(PROJECT_ROOT))

# Function to print section headers
def print_section(title):
    print("\n" + "=" * 80)
    print(f" {title} ".center(80, "="))
    print("=" * 80)

# Function to print status messages
def print_status(message, success=True):
    status = "✅" if success else "❌"
    print(f"{status} {message}")

print_section("ENVIRONMENT VERIFICATION")

# 1. Check Python version
python_version = sys.version
print_status(f"Python Version: {python_version}")

# 2. Check dependencies
try:
    import langchain
    print_status(f"LangChain Version: {langchain.__version__}")
except ImportError:
    print_status("LangChain not installed", False)
    print("Installing required packages...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", os.path.join(PROJECT_ROOT, "requirements.txt")])
    # Try importing again
    try:
        import langchain
        print_status(f"LangChain installed successfully: {langchain.__version__}")
    except ImportError:
        print_status("Failed to install LangChain", False)
        sys.exit(1)

# Import required modules now that dependencies are installed
try:
    from config.settings import settings
    from utils.helpers import check_ollama_connection
    print_status("Project modules imported successfully")
except ImportError as e:
    print_status(f"Failed to import project modules: {e}", False)
    sys.exit(1)

print_section("OLLAMA VERIFICATION")

# Check if Ollama is running
ollama_status = check_ollama_connection()
print_status(f"Ollama Status: {ollama_status['status']}")

if ollama_status['status'] != 'connected':
    print_status(f"Ollama connection failed: {ollama_status['message']}", False)
    print("\nPlease make sure Ollama is installed and running:")
    print("1. Download from https://ollama.ai/download")
    print("2. Start Ollama")
    print("3. Run: ollama pull llama3.2")
    print("4. Run: ollama pull nomic-embed-text")
    sys.exit(1)

# Check if required models are available
required_models = ["llama3.2", "nomic-embed-text"]
available_models = ollama_status.get('available_models', [])

for model in required_models:
    model_available = any(model in m for m in available_models)
    print_status(f"Model '{model}' available", model_available)
    
    if not model_available:
        print(f"Model '{model}' not found. Attempting to pull...")
        try:
            result = subprocess.run(["ollama", "pull", model], 
                                    capture_output=True, 
                                    text=True,
                                    timeout=60)
            if result.returncode == 0:
                print_status(f"Successfully pulled model '{model}'")
            else:
                print_status(f"Failed to pull model '{model}': {result.stderr}", False)
                print(f"Please manually run: ollama pull {model}")
        except Exception as e:
            print_status(f"Error pulling model '{model}': {e}", False)
            print(f"Please manually run: ollama pull {model}")

print_section("KNOWLEDGE BASE VERIFICATION")

# Check if knowledge base is set up
try:
    from chatbot.knowledge_base import KnowledgeBase
    
    # Check if knowledge directory exists and has files
    knowledge_dir = os.path.join(PROJECT_ROOT, "data", "knowledge")
    knowledge_files = [f for f in os.listdir(knowledge_dir) if os.path.isfile(os.path.join(knowledge_dir, f))]
    
    print_status(f"Knowledge directory: {knowledge_dir}")
    print_status(f"Knowledge files: {', '.join(knowledge_files)}")
    
    # Initialize knowledge base
    kb = KnowledgeBase()
    kb_info = kb.get_collection_info()
    
    print_status(f"Knowledge base initialized")
    print_status(f"Collection status: {kb_info.get('status')}")
    print_status(f"Document count: {kb_info.get('document_count', 0)}")
    
    # If empty, suggest running setup script
    if kb_info.get('status') == 'empty':
        print("\nKnowledge base is empty. You should run:")
        print("python setup_knowledge_base.py")
    
except Exception as e:
    print_status(f"Error verifying knowledge base: {e}", False)

print_section("BASIC CHATBOT TEST")

# Test initializing the chatbot
try:
    from chatbot import CustomerServiceBot
    from chatbot.memory import ConversationMemory
    
    # Test memory
    memory = ConversationMemory()
    print_status(f"Memory initialized with session: {memory.session_id}")
    
    # Test chatbot initialization
    bot = CustomerServiceBot()
    print_status(f"Chatbot initialized with session: {bot.memory.session_id}")
    
    # Test a simple conversation
    greeting = bot.get_greeting()
    print_status(f"Greeting generated: {greeting['response'][:50]}...")
    
    # Test generating a response
    test_question = "What are your support hours?"
    print(f"\nTesting question: '{test_question}'")
    print("Generating response (this may take a moment)...")
    
    response = bot.process_message(test_question)
    print("\nResponse from chatbot:")
    print("-" * 40)
    print(response["response"])
    print("-" * 40)
    
    print_status("Chatbot is functioning")
    
except Exception as e:
    print_status(f"Error testing chatbot: {e}", False)

print_section("SYSTEM SUMMARY")

# Check system readiness
try:
    from utils.helpers import get_system_status
    status = get_system_status()
    
    print_status(f"Ollama connection: {status['ollama']['status']}")
    print_status(f"Model: {settings.MODEL_NAME}")
    print_status(f"Knowledge base ready: {kb_info.get('status') == 'ready'}")
    print_status(f"Chatbot functional: {bot is not None}")
    
    print("\n🎉 System is ready to use!")
    print("\nTo start the chatbot interface:")
    print("streamlit run app.py")
    print("\nAccess in your browser at: http://localhost:8501")
    
except Exception as e:
    print_status(f"Error generating system summary: {e}", False)
