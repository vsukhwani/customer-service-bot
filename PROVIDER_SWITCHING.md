# Provider Switching Guide

This guide explains how to switch between different Language Model (LLM) providers in the Customer Service Bot.

## Available Providers

The application supports two LLM providers:

1. **Groq** (cloud): Uses Groq's cloud API for faster inference (Default)
2. **Ollama** (local): Runs models locally on your machine (Alternative)

## How to Switch Providers

### Method 1: Using the UI

1. Start the application with `streamlit run app.py`
2. In the sidebar under "LLM Provider", select your desired provider (Ollama or Groq)
3. Click the "Apply Provider Change" button
4. Follow the restart instructions displayed in the sidebar
5. Use one of the restart scripts:
   - Windows Command Prompt: `restart.bat`
   - Windows PowerShell: `.\restart.ps1`
   - Linux/Mac: `./restart.sh`

### Method 2: Editing .env File Directly

1. Open the `.env` file in a text editor
2. Change the `LLM_PROVIDER` value to either `ollama` or `groq`
3. Save the file
4. Restart the application using one of the restart scripts

## Provider-Specific Setup

### Ollama Setup

Before using Ollama, ensure:

1. Ollama is installed on your system ([Download from ollama.ai](https://ollama.ai/download))
2. The Ollama service is running
3. Required models are downloaded:
   ```
   ollama pull llama3.2
   ```

### Groq Setup

Before using Groq, ensure:

1. You have a Groq API key ([Get it from console.groq.com/keys](https://console.groq.com/keys))
2. Your API key is properly set in the `.env` file:
   ```
   GROQ_API_KEY=your_api_key_here
   ```
   - For production, consider encrypting your API key:
     ```
     python utils/encrypt_api_key.py
     ```

## Troubleshooting

If you encounter issues switching providers:

1. Run the diagnostics tool:
   ```
   python utils/diagnostics.py
   ```
   This will check your configuration, connections, and dependencies.

2. Verify the correct provider is set in the `.env` file.

3. Make sure you've fully restarted the application after changing providers.

4. Check the provider-specific requirements (Ollama running or Groq API key).

## Why Restart is Required

Streamlit loads environment variables when the application starts and doesn't automatically reload them when they change. A full restart is required to load the new provider configuration.

## Advanced: Runtime Provider Detection

For developers: The application now includes enhanced provider detection through:

1. Direct `.env` file reading for the most up-to-date configuration
2. Clear indicators for provider mismatches
3. Detailed diagnostics to identify configuration issues

If you need to add a new provider, see the `config/settings.py` and `utils/config_reloader.py` files.
