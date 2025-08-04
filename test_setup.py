"""Simple test script to verify the chatbot setup."""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    
    try:
        from config.settings import settings
        print("✅ Settings imported")
    except ImportError as e:
        print(f"❌ Settings import failed: {e}")
        return False
    
    try:
        from utils.helpers import check_ollama_connection
        print("✅ Helpers imported")
    except ImportError as e:
        print(f"❌ Helpers import failed: {e}")
        return False
    
    try:
        from chatbot.memory import ConversationMemory
        print("✅ Memory module imported")
    except ImportError as e:
        print(f"❌ Memory import failed: {e}")
        return False
    
    # Test Ollama connection
    try:
        status = check_ollama_connection()
        print(f"🔍 Ollama status: {status['status']}")
        if status['status'] == 'connected':
            print("✅ Ollama is accessible")
        else:
            print(f"⚠️ Ollama issue: {status['message']}")
    except Exception as e:
        print(f"❌ Ollama connection test failed: {e}")
    
    return True

def test_basic_functionality():
    """Test basic chatbot functionality."""
    print("\nTesting basic functionality...")
    
    try:
        from chatbot import CustomerServiceBot
        from chatbot.memory import ConversationMemory
        
        # Test memory
        memory = ConversationMemory()
        print(f"✅ Memory initialized with session: {memory.session_id}")
        
        # Test conversation
        memory.add_user_message("Hello")
        memory.add_ai_message("Hi there! How can I help you?")
        
        history = memory.get_chat_history_string()
        if "Hello" in history and "Hi there" in history:
            print("✅ Memory is working correctly")
        else:
            print("❌ Memory test failed")
            return False
        
        print("✅ Basic functionality test passed")
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🤖 Customer Service Chatbot - System Test")
    print("=" * 50)
    
    success = True
    
    # Test imports
    if not test_imports():
        success = False
    
    # Test basic functionality
    if not test_basic_functionality():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All tests passed! The system is ready to use.")
        print("\nTo start the chatbot:")
        print("1. Ensure Ollama is running")
        print("2. Run: python setup_knowledge_base.py")
        print("3. Run: streamlit run app.py")
    else:
        print("💥 Some tests failed. Please check the error messages above.")
        print("\nTroubleshooting:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Check if Ollama is installed and running")
        print("3. Pull required models: ollama pull llama3.2 && ollama pull nomic-embed-text")

if __name__ == "__main__":
    main()
