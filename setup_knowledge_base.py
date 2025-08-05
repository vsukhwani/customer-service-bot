"""Setup script to initialize the knowledge base with sample data."""

import logging
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from chatbot.knowledge_base import KnowledgeBase
from config.settings import settings
from utils.helpers import check_llm_connection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """Initialize the knowledge base with documents."""
    print("🤖 Customer Service Bot - Knowledge Base Setup")
    print("=" * 50)
    
    # Check LLM connection
    print(f"Checking {settings.LLM_PROVIDER} connection...")
    llm_status = check_llm_connection()
    print(f"Status: {llm_status['status']}")
    
    if llm_status['status'] != 'connected':
        print(f"❌ Error: {llm_status['message']}")
        
        if settings.LLM_PROVIDER == "ollama":
            print("\nPlease ensure Ollama is running and try again.")
            print("Installation instructions:")
            print("1. Download Ollama from https://ollama.ai/download")
            print("2. Install and start Ollama")
            print("3. Run: ollama pull llama3.2")
            print("4. Run: ollama pull nomic-embed-text")
        elif settings.LLM_PROVIDER == "groq":
            print("\nPlease ensure your Groq API key is valid:")
            print("1. Get a Groq API key from https://console.groq.com/keys")
            print("2. Add it to your .env file: GROQ_API_KEY=your-key-here")
        
        return False
    
    if settings.LLM_PROVIDER == "ollama" and not llm_status.get('model_available', False):
        print(f"❌ Required model '{settings.OLLAMA_MODEL_NAME}' not found.")
        print(f"Available models: {', '.join(llm_status.get('available_models', []))}")
        print(f"\nPlease pull the required model:")
        print(f"ollama pull {settings.OLLAMA_MODEL_NAME}")
        return False
    
    print(f"✅ {settings.LLM_PROVIDER.capitalize()} is connected with {llm_status.get('model', '')}")
    
    # Initialize knowledge base
    print("\nInitializing knowledge base...")
    try:
        kb = KnowledgeBase()
        print("✅ Knowledge base initialized")
    except Exception as e:
        print(f"❌ Error initializing knowledge base: {e}")
        return False
    
    # Check if knowledge directory exists
    knowledge_path = settings.KNOWLEDGE_DATA_PATH
    if not os.path.exists(knowledge_path):
        print(f"❌ Knowledge data directory not found: {knowledge_path}")
        print("Creating directory and adding sample documents...")
        os.makedirs(knowledge_path, exist_ok=True)
    
    # Load documents
    print(f"\nLoading documents from {knowledge_path}...")
    try:
        documents = kb.load_documents(knowledge_path)
        
        if not documents:
            print("⚠️  No documents found in knowledge directory.")
            print("Please add .txt, .md, or .csv files to the data/knowledge/ directory.")
            return True
        
        print(f"📄 Found {len(documents)} documents")
        
        # Add documents to knowledge base
        print("Adding documents to vector database...")
        kb.add_documents(documents)
        
        # Get collection info
        info = kb.get_collection_info()
        print(f"✅ Knowledge base setup complete!")
        print(f"📊 Collection: {info['name']}")
        print(f"📄 Documents: {info['document_count']}")
        print(f"🟢 Status: {info['status']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error setting up knowledge base: {e}")
        logger.error(f"Knowledge base setup error: {e}", exc_info=True)
        return False

def reset_knowledge_base():
    """Reset the knowledge base (for testing purposes)."""
    print("⚠️  Resetting knowledge base...")
    try:
        kb = KnowledgeBase()
        kb.reset_knowledge_base()
        print("✅ Knowledge base reset complete")
        return True
    except Exception as e:
        print(f"❌ Error resetting knowledge base: {e}")
        return False

if __name__ == "__main__":
    # Check for reset flag
    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        reset_knowledge_base()
    
    # Run main setup
    success = main()
    
    if success:
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run: streamlit run app.py")
        print("2. Open your browser to http://localhost:8501")
        print("3. Start chatting with your customer service bot!")
    else:
        print("\n💥 Setup failed. Please check the error messages above.")
        sys.exit(1)
