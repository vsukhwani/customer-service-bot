# Quick Start Guide

This guide will help you set up and test your Customer Service Chatbot.

## Prerequisites

1. **Python 3.8+**
2. **Ollama** - Download from [ollama.ai](https://ollama.ai/download)
3. **Git** (optional, for version control)

## Option 1: Automated Setup (Recommended)

For Windows users, we've created a script that automates the setup and testing process:

```powershell
# Navigate to the project directory
cd "c:\Users\Vikas.Sukhwani\myprojects\youtube-transcript-chromeplugin\customer-service-bot"

# Run the setup script
.\setup_and_test.bat
```

This script will:
1. Check your Python installation
2. Install dependencies
3. Set up environment files
4. Guide you through Ollama setup
5. Initialize the knowledge base
6. Run system tests
7. Provide next steps

## Option 2: Manual Setup

If you prefer to set up manually or are on a non-Windows system, follow these steps:

### Step 1: Create a Python Virtual Environment

```bash
# Navigate to the project directory
cd "c:\Users\Vikas.Sukhwani\myprojects\youtube-transcript-chromeplugin\customer-service-bot"

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Set Up Environment

```bash
# Copy environment template
copy .env.example .env
# On macOS/Linux:
# cp .env.example .env
```

### Step 4: Install and Run Ollama

1. Download Ollama from [ollama.ai/download](https://ollama.ai/download)
2. Install and start Ollama
3. Pull the required models:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### Step 5: Initialize Knowledge Base

```bash
python setup_knowledge_base.py
```

### Step 6: Test the System

```bash
python test_chatbot.py
```

### Step 7: Start the Chatbot

```bash
streamlit run app.py
```

Then open your browser to: http://localhost:8501

## Troubleshooting

### Common Issues

1. **Ollama Not Running**
   - Ensure Ollama is installed and running
   - Check the status with: `ollama list`

2. **Model Not Found**
   - Pull the model manually: `ollama pull llama3.2`
   - Pull the embedding model: `ollama pull nomic-embed-text`

3. **Package Installation Errors**
   - Try upgrading pip: `pip install --upgrade pip`
   - Install packages individually: `pip install langchain langchain-community langchain-ollama streamlit`

4. **Connection Errors**
   - Ensure Ollama is running on port 11434
   - Check firewall settings
   - Verify the OLLAMA_BASE_URL in your .env file

5. **Knowledge Base Issues**
   - Reset the knowledge base: `python setup_knowledge_base.py --reset`
   - Check file permissions in the data directory

## Testing the Chatbot

Once the chatbot is running, you can ask it questions like:

- "What are your support hours?"
- "How do I reset my password?"
- "What payment methods do you accept?"
- "Tell me about your pricing plans."
- "I need to speak to a human agent."

## Customizing the Chatbot

To customize the chatbot for your specific business:

1. Edit the company name in `.env`
2. Add domain-specific knowledge to `data/knowledge/`
3. Run `python setup_knowledge_base.py` to update the knowledge base
4. Customize prompts in `chatbot/prompts.py`

## Getting Help

If you encounter any issues, please check the project documentation or open an issue on the project repository.
