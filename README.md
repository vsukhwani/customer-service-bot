# Customer Service Chatbot with LangChain

A sophisticated customer service chatbot that supports both local and cloud-based LLM providers, with robust fallback mechanisms and enhanced security features.

## Features

- **Flexible LLM Providers**: 
  - **Groq API** (Recommended): Cloud-based for higher performance
  - **Ollama**: Local operation for complete data privacy
- **Provider Switching**: Easily switch between providers through the UI
- **Secure API Key Management**: Encrypted storage of API keys
- **Robust Embeddings**: Multi-tiered fallback system for embeddings
- **Intelligent Conversations**: LangChain-powered conversation management with memory
- **Knowledge Base**: Vector database for storing and retrieving customer service information
- **Web Interface**: User-friendly Streamlit interface
- **Conversation History**: Persistent chat sessions with context awareness
- **Customizable Responses**: Easy to configure for different business domains
- **Diagnostics Tools**: Comprehensive system checks and troubleshooting

## Prerequisites

1. **Python 3.8+**
2. **Choose your LLM provider:**
   - **Recommended: Groq API (Cloud)**
     - Groq API key ([Get one here](https://console.groq.com/keys))
     - No local model installation needed
   - **Alternative: Ollama (Local)**
     - Ollama installed locally ([Download from ollama.ai](https://ollama.ai/download))
     - Llama3.2 model pulled in Ollama

## Prerequisites

1. **Python 3.8+**
2. **Choose your LLM provider:**
   - **Option A: Ollama (Local)**
     - Ollama installed locally
     - Llama3.2 model pulled in Ollama
   - **Option B: Groq API (Cloud)**
     - Groq API key ([Get one here](https://console.groq.com/keys))

## Quick Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vsukhwani/customer-service-bot.git
cd customer-service-bot
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# Set LLM_PROVIDER=groq (recommended) or LLM_PROVIDER=ollama
# If using Groq, add your GROQ_API_KEY
```

### 4. (Optional) Encrypt Your API Key

If using Groq, you can encrypt your API key for added security:

```bash
python utils/encrypt_api_key.py
```

### 5. Initialize Knowledge Base

```bash
python setup_knowledge_base.py
```

### 6. Run the Chatbot

```bash
# Using the provided scripts (recommended)
# Windows: restart.bat or .\restart.ps1
# Linux/Mac: ./restart.sh

# Or directly with Streamlit
streamlit run app.py
```

### 7. Switching Providers

You can switch providers using the UI or the provided utility:

```bash
# Using the scripts
# Windows: switch_provider.bat or .\switch_provider.ps1
# Linux/Mac: ./switch_provider.sh

# Or directly with Python
python utils/change_provider.py groq   # Switch to Groq
python utils/change_provider.py ollama # Switch to Ollama
```

For more details on provider switching, see [PROVIDER_SWITCHING.md](PROVIDER_SWITCHING.md).

## Project Structure

```
customer-service-bot/
├── app.py                      # Main Streamlit application
├── chatbot/
│   ├── __init__.py
│   ├── core.py                # Core chatbot logic
│   ├── memory.py              # Conversation memory management
│   ├── knowledge_base.py      # Vector database operations
│   └── prompts.py             # System prompts and templates
├── config/
│   └── settings.py            # Configuration management
├── data/
│   ├── knowledge/             # Knowledge base documents
│   └── conversations/         # Chat history storage
├── utils/
│   ├── __init__.py
│   ├── helpers.py             # Utility functions
│   ├── encryption.py          # API key encryption tools
│   ├── encrypt_api_key.py     # Script to encrypt API keys
│   ├── config_reloader.py     # Dynamic configuration tools
│   ├── change_provider.py     # Provider switching utility
│   └── diagnostics.py         # System diagnostics tool
├── restart.bat                # Windows restart script
├── restart.ps1                # PowerShell restart script
├── restart.sh                 # Linux/Mac restart script
├── switch_provider.bat        # Windows provider switch script
├── switch_provider.ps1        # PowerShell provider switch script
├── switch_provider.sh         # Linux/Mac provider switch script
├── setup_knowledge_base.py    # Initialize knowledge database
├── PROVIDER_SWITCHING.md      # Provider switching guide
├── requirements.txt           # Python dependencies
├── .env.example               # Environment template
└── README.md                  # This file
```

## Configuration

The chatbot can be customized through environment variables:

- `LLM_PROVIDER`: Choose between "ollama" or "groq" (default: ollama)

### Ollama Configuration
- `OLLAMA_BASE_URL`: Ollama server URL (default: http://localhost:11434)
- `OLLAMA_MODEL_NAME`: LLM model name (default: llama3.2)

### Groq Configuration
- `GROQ_API_KEY`: Your Groq API key
- `GROQ_MODEL_NAME`: Groq model to use (default: llama-3.1-8b-instant)

### Common Configuration
- `TEMPERATURE`: Model temperature (default: 0.7)
- `MAX_TOKENS`: Maximum tokens to generate (default: 1000)
- `VECTOR_DB_PATH`: Path for ChromaDB storage
- `MAX_CONVERSATION_LENGTH`: Maximum conversation history length
- `COMPANY_NAME`: Your company name for personalized responses

## Usage

1. Start the Streamlit app: `streamlit run app.py`
2. Open your browser to `http://localhost:8501`
3. Start chatting with your customer service bot!

## Customization

### Adding Knowledge Base Content

1. Add documents to `data/knowledge/`
2. Run `python setup_knowledge_base.py` to update the vector database

### Modifying System Prompts

Edit `chatbot/prompts.py` to customize the bot's personality and behavior.

### Extending Functionality

The modular structure makes it easy to add new features:
- Custom integrations in `utils/`
- Enhanced memory systems in `chatbot/memory.py`
- Additional data sources in `chatbot/knowledge_base.py`

## License

MIT License - Feel free to modify and use for your projects!
