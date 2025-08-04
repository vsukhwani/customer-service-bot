# Customer Service Chatbot with LangChain, Ollama & Llama3.2

A sophisticated customer service chatbot built with LangChain, using Ollama to run Llama3.2 locally for privacy and control.

## Features

- **Local AI Processing**: Uses Ollama with Llama3.2 for complete data privacy
- **Intelligent Conversations**: LangChain-powered conversation management with memory
- **Knowledge Base**: Vector database for storing and retrieving customer service information
- **Web Interface**: User-friendly Streamlit interface
- **Conversation History**: Persistent chat sessions with context awareness
- **Customizable Responses**: Easy to configure for different business domains

## Prerequisites

1. **Python 3.8+**
2. **Ollama installed locally**
3. **Llama3.2 model pulled in Ollama**

## Quick Setup

### 1. Install Ollama and Llama3.2

```bash
# Install Ollama (Windows)
# Download from: https://ollama.ai/download

# Pull Llama3.2 model
ollama pull llama3.2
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
```

### 4. Initialize Knowledge Base

```bash
python setup_knowledge_base.py
```

### 5. Run the Chatbot

```bash
streamlit run app.py
```

## Project Structure

```
customer-service-bot/
├── app.py                 # Main Streamlit application
├── chatbot/
│   ├── __init__.py
│   ├── core.py           # Core chatbot logic
│   ├── memory.py         # Conversation memory management
│   ├── knowledge_base.py # Vector database operations
│   └── prompts.py        # System prompts and templates
├── data/
│   ├── knowledge/        # Knowledge base documents
│   └── conversations/    # Chat history storage
├── config/
│   └── settings.py       # Configuration management
├── utils/
│   ├── __init__.py
│   └── helpers.py        # Utility functions
├── setup_knowledge_base.py
├── requirements.txt
├── .env.example
└── README.md
```

## Configuration

The chatbot can be customized through environment variables:

- `OLLAMA_BASE_URL`: Ollama server URL (default: http://localhost:11434)
- `MODEL_NAME`: LLM model name (default: llama3.2)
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
