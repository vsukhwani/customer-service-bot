# Project Structure Documentation

## Overview
This customer service chatbot is built with a modular architecture using LangChain, Ollama, and Llama3.2 for local AI processing.

## Directory Structure

```
customer-service-bot/
├── 📄 app.py                     # Main Streamlit web application
├── 📄 setup_knowledge_base.py    # Knowledge base initialization script
├── 📄 test_setup.py              # System test and validation script
├── 📄 setup.bat                  # Windows setup script
├── 📄 requirements.txt           # Python dependencies
├── 📄 README.md                  # Project documentation
├── 📄 .env.example               # Environment configuration template
├── 📄 .gitignore                 # Git ignore rules
│
├── 📁 config/                    # Configuration management
│   └── 📄 settings.py            # Application settings and environment variables
│
├── 📁 chatbot/                   # Core chatbot implementation
│   ├── 📄 __init__.py            # Package initialization
│   ├── 📄 core.py                # Main chatbot class and logic
│   ├── 📄 memory.py              # Conversation memory management
│   ├── 📄 knowledge_base.py      # Vector database operations (ChromaDB)
│   └── 📄 prompts.py             # System prompts and templates
│
├── 📁 utils/                     # Utility functions
│   ├── 📄 __init__.py            # Package initialization
│   └── 📄 helpers.py             # Helper functions and system checks
│
└── 📁 data/                      # Data storage
    ├── 📁 knowledge/             # Knowledge base documents
    │   ├── 📄 faq.md             # Frequently asked questions
    │   ├── 📄 product_info.md    # Product information
    │   └── 📄 policies.md        # Customer service policies
    ├── 📁 conversations/         # Saved chat sessions (auto-generated)
    └── 📁 chroma_db/             # Vector database storage (auto-generated)
```

## Component Overview

### 🎯 Core Components

#### `chatbot/core.py` - CustomerServiceBot
- Main chatbot orchestration
- Handles user input processing
- Manages RAG (Retrieval-Augmented Generation)
- Escalation detection and handling
- Session management

#### `chatbot/memory.py` - ConversationMemory
- Persistent conversation storage
- Context window management
- Session restoration
- Chat history formatting

#### `chatbot/knowledge_base.py` - KnowledgeBase
- ChromaDB vector database operations
- Document loading and processing
- Semantic search capabilities
- Context retrieval for RAG

#### `chatbot/prompts.py` - System Prompts
- Customer service personality definition
- RAG prompt templates
- Escalation triggers and messages
- Conversation context formatting

### 🔧 Configuration & Utilities

#### `config/settings.py` - Settings Management
- Environment variable loading
- Default configuration values
- Ollama connection settings
- Data path configuration

#### `utils/helpers.py` - Helper Functions
- Ollama connectivity testing
- Input sanitization
- Response formatting
- System status monitoring

### 🌐 Web Interface

#### `app.py` - Streamlit Application
- Web-based chat interface
- Real-time conversation display
- System status monitoring
- Session management UI
- Responsive design with custom CSS

### 📊 Data Management

#### `data/knowledge/` - Knowledge Base
- Markdown files with company information
- FAQ documents
- Product documentation
- Customer service policies

#### `data/conversations/` - Chat History
- JSON files with conversation sessions
- Automatic persistence
- Session restoration capability

#### `data/chroma_db/` - Vector Database
- ChromaDB persistent storage
- Document embeddings
- Semantic search indices

## Key Features

### 🤖 AI Capabilities
- **Local Processing**: Uses Ollama with Llama3.2 for complete privacy
- **RAG Implementation**: Retrieval-Augmented Generation for accurate responses
- **Context Awareness**: Maintains conversation history and context
- **Escalation Detection**: Automatically identifies requests for human agents

### 💾 Data Management
- **Vector Search**: Semantic search through knowledge base
- **Persistent Memory**: Conversations saved across sessions
- **Document Processing**: Automatic loading of markdown, text, and CSV files
- **Embedding Generation**: Local embeddings using Ollama

### 🔒 Privacy & Security
- **Local AI**: All processing happens on your machine
- **Data Encryption**: Secure storage of conversation data
- **No External APIs**: No data sent to third-party services
- **Session Isolation**: Each conversation is independently managed

### 🎨 User Experience
- **Web Interface**: Clean, responsive Streamlit interface
- **Real-time Chat**: Instant message processing and display
- **Status Monitoring**: System health and connectivity indicators
- **Session Management**: Easy conversation clearing and new session creation

## Extensibility

### Adding New Knowledge
1. Add documents to `data/knowledge/`
2. Run `python setup_knowledge_base.py`
3. Documents automatically processed and indexed

### Customizing Prompts
- Edit `chatbot/prompts.py` to modify bot personality
- Adjust system behavior and response templates
- Configure escalation triggers

### Extending Functionality
- Add new data sources in `knowledge_base.py`
- Implement additional memory types in `memory.py`
- Create custom integrations in `utils/helpers.py`

### Configuration Options
- Modify `config/settings.py` for system settings
- Use environment variables for deployment-specific configuration
- Adjust model parameters and behavior settings

## Performance Considerations

### Memory Usage
- Conversation history limited by `MAX_CONVERSATION_LENGTH`
- Vector database optimized for fast retrieval
- Document chunking for efficient processing

### Response Time
- Local Ollama processing for fast responses
- Cached embeddings for repeated queries
- Efficient vector search algorithms

### Scalability
- Stateless session design for horizontal scaling
- Persistent storage for conversation continuity
- Modular architecture for easy component replacement
