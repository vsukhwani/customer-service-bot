"""Streamlit web application for the customer service chatbot."""

import streamlit as st
import logging
import sys
import re
import os
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from chatbot import CustomerServiceBot
from chatbot.memory import ConversationMemory
from config.settings import settings
from utils.helpers import check_ollama_connection, get_system_status
from utils.config_reloader import reload_env_settings, update_env_file

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=f"{settings.COMPANY_NAME} - Customer Service",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border: 1px solid #e6e6e6;
    }
    .user-message {
        background-color: #f0f8ff;
        border-left: 4px solid #1f77b4;
    }
    .assistant-message {
        background-color: #f8f9fa;
        border-left: 4px solid #28a745;
    }
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 0.5rem;
    }
    .status-online { background-color: #28a745; }
    .status-offline { background-color: #dc3545; }
    .status-warning { background-color: #ffc107; }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'first_load' not in st.session_state:
        st.session_state.first_load = True

def check_system_status():
    """Check system status and display in sidebar."""
    status = get_system_status()
    llm_status = status['llm']
    
    # Get provider information
    env_info = status.get('env_file', {})
    env_provider = env_info.get('provider')
    settings_provider = env_info.get('settings_provider')
    provider = settings_provider  # Use settings provider for display since that's what's active
    
    st.sidebar.markdown("### 🔧 System Status")
    
    # Add environment diagnostics
    providers_match = env_info.get('match', False)
    
    if not providers_match:
        st.sidebar.warning(f"⚠️ **Provider Mismatch**: .env={env_provider}, settings={settings_provider}")
        st.sidebar.info("App restart required to apply changes from .env file")
    
    # LLM Provider Status
    if provider == "ollama":
        # Ollama status
        if llm_status['status'] == 'connected':
            status_color = "status-online"
            status_text = "✅ Connected"
            model_available = llm_status.get('model_available', False)
            if not model_available:
                status_color = "status-warning"
                status_text = "⚠️ Model Missing"
        else:
            status_color = "status-offline"
            status_text = "❌ Disconnected"
        
        st.sidebar.markdown(
            f'<div><span class="status-indicator {status_color}"></span><strong>Ollama:</strong> {status_text}</div>',
            unsafe_allow_html=True
        )
    elif provider == "groq":
        # Groq API status
        if llm_status['status'] == 'connected':
            status_color = "status-online"
            status_text = "✅ Connected"
        else:
            status_color = "status-offline"
            status_text = "❌ API Error"
        
        st.sidebar.markdown(
            f'<div><span class="status-indicator {status_color}"></span><strong>Groq API:</strong> {status_text}</div>',
            unsafe_allow_html=True
        )
    
    # Model information
    st.sidebar.markdown(f"**Provider:** {provider.capitalize()}")
    st.sidebar.markdown(f"**Model:** {settings.MODEL_NAME}")
    st.sidebar.markdown(f"**Temperature:** {settings.TEMPERATURE}")
    
    return llm_status

def initialize_chatbot():
    """Initialize or get the chatbot instance."""
    try:
        if st.session_state.chatbot is None:
            st.session_state.chatbot = CustomerServiceBot.create_new_session()
            st.session_state.session_id = st.session_state.chatbot.memory.session_id
            
            # Add greeting message
            if st.session_state.first_load:
                greeting = st.session_state.chatbot.get_greeting()
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": greeting["response"],
                    "timestamp": datetime.now()
                })
                st.session_state.first_load = False
        
        return True
    except Exception as e:
        st.error(f"Failed to initialize chatbot: {e}")
        return False

def display_chat_messages():
    """Display chat messages in the main area."""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def handle_user_input():
    """Handle user input and generate bot response."""
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now()
        })
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate bot response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.chatbot.process_message(prompt)
                    bot_message = response["response"]
                    
                    st.markdown(bot_message)
                    
                    # Add bot message to chat
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": bot_message,
                        "timestamp": datetime.now()
                    })
                    
                    # Show escalation notice if requested
                    if response.get("escalation_requested"):
                        st.info("🔄 This conversation has been flagged for human agent review.")
                    
                except Exception as e:
                    # Add more detailed error logging
                    error_type = type(e).__name__
                    error_msg = str(e)
                    logger.error(f"Error in handle_user_input: {error_type} - {error_msg}")
                    
                    # Display a more helpful error message
                    friendly_error = "I apologize, but I'm experiencing technical difficulties. Please try again."
                    st.error(f"{friendly_error}\n\nError details: {error_type} - {error_msg}")
                    
                    # Add the error message to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": friendly_error,
                        "timestamp": datetime.now()
                    })

def sidebar_controls():
    """Create sidebar controls and information."""
    st.sidebar.markdown("### 💬 Conversation Controls")
    
    # Clear conversation button
    if st.sidebar.button("🗑️ Clear Conversation"):
        if st.session_state.chatbot:
            st.session_state.chatbot.clear_conversation()
        st.session_state.messages = []
        st.session_state.first_load = True
        st.rerun()
    
    # New session button
    if st.sidebar.button("🆕 New Session"):
        st.session_state.chatbot = None
        st.session_state.messages = []
        st.session_state.session_id = None
        st.session_state.first_load = True
        st.rerun()
    
    st.sidebar.markdown("---")
    
    # Session information
    if st.session_state.session_id:
        st.sidebar.markdown("### 📊 Session Info")
        st.sidebar.markdown(f"**Session ID:** `{st.session_state.session_id[:15]}...`")
        st.sidebar.markdown(f"**Messages:** {len(st.session_state.messages)}")
        
        if st.session_state.chatbot:
            info = st.session_state.chatbot.get_session_info()
            kb_info = info.get('knowledge_base', {})
            st.sidebar.markdown(f"**KB Documents:** {kb_info.get('document_count', 0)}")
    
    st.sidebar.markdown("---")
    
    # Conversation history
    st.sidebar.markdown("### 📈 Recent Sessions")
    try:
        conversations = ConversationMemory.list_conversations()[:5]  # Show last 5
        if conversations:
            for conv in conversations:
                session_short = conv['session_id'][:15] + "..."
                message_count = conv.get('message_count', 0)
                st.sidebar.markdown(f"• `{session_short}` ({message_count} msgs)")
        else:
            st.sidebar.markdown("*No previous sessions*")
    except Exception:
        st.sidebar.markdown("*Error loading sessions*")

def main():
    """Main application function."""
    initialize_session_state()
    
    # Header
    st.markdown(f'<h1 class="main-header">🤖 {settings.COMPANY_NAME} Customer Service</h1>', unsafe_allow_html=True)
    
    # Provider selection in sidebar
    st.sidebar.markdown("### 🚀 LLM Provider")
    
    # Get latest settings from .env file
    env_settings = reload_env_settings()
    current_env_provider = env_settings.get("provider", "ollama")
    
    # Get provider from settings module for comparison
    settings_provider = settings.LLM_PROVIDER
    
    # Log diagnostic information
    logger.info(f"Current provider from .env: {current_env_provider}")
    logger.info(f"Current provider from settings: {settings_provider}")
    
    # Display provider mismatch warning if needed
    if current_env_provider != settings_provider:
        st.sidebar.warning(
            f"⚠️ **Configuration Mismatch Detected**\n\n"
            f"Environment file: **{current_env_provider}**\n"
            f"Loaded settings: **{settings_provider}**\n\n"
            "A full application restart is required to apply changes."
        )
    
    # Provider selector
    selected_provider = st.sidebar.radio(
        "Select LLM Provider",
        options=["groq", "ollama"],  # Changed order to put Groq first
        index=0 if current_env_provider == "groq" else 1,
        help="Choose between cloud-based Groq (recommended) or local Ollama",
        key="provider_selector"
    )
    
    # Detect if provider was changed
    if selected_provider != current_env_provider:
        st.sidebar.warning(
            f"⚠️ Provider will change from **{current_env_provider}** to **{selected_provider}**\n\n"
            "Click 'Apply Provider Change' to update configuration."
        )
        
        # Create columns for action buttons
        col1, col2 = st.sidebar.columns(2)
        
        if col1.button("Apply Provider Change", key="apply_provider"):
            # Update the .env file
            update_result = update_env_file("LLM_PROVIDER", selected_provider)
            
            if update_result["success"]:
                # Successfully updated .env
                st.sidebar.success(f"✅ Provider updated to **{selected_provider.upper()}**")
                
                # Get the updated settings
                updated_settings = reload_env_settings()
                
                # Show restart instructions with clear details
                st.sidebar.info(
                    "### **RESTART REQUIRED**\n\n"
                    "To apply the changes, please restart the application:\n\n"
                    "1. Go to the terminal where you started the app\n"
                    "2. Press **CTRL+C** to stop the application\n"
                    "3. Run the restart script:\n"
                    "   • Windows: `restart.bat` or `.\restart.ps1`\n"
                    "   • Unix: `./restart.sh`"
                )
                
                # Add JavaScript to automatically refresh the page after 1 second
                st.markdown(
                    """
                    <script>
                    setTimeout(function() {
                        window.location.reload();
                    }, 1000);
                    </script>
                    """,
                    unsafe_allow_html=True
                )
                
                # Create button to open the restart guide
                if st.sidebar.button("📋 Restart Guide", key="restart_guide"):
                    st.sidebar.markdown("""
                    ### 🔄 Manual Restart Steps
                    
                    1. **Stop the current application** by pressing CTRL+C in the terminal
                    2. **Run diagnostics** to check your setup:
                       ```
                       python utils/diagnostics.py
                       ```
                    3. **Restart the application**:
                       ```
                       streamlit run app.py
                       ```
                    
                    Or simply run the restart script:
                    ```
                    restart.bat    # Windows cmd
                    ./restart.ps1  # Windows PowerShell
                    ./restart.sh   # Linux/Mac
                    ```
                    """)
                
                # Provider-specific setup instructions
                if selected_provider == "ollama":
                    st.sidebar.info(
                        "### **OLLAMA SETUP**\n\n"
                        "Before restarting, ensure Ollama is running:\n\n"
                        "1. Make sure Ollama is installed\n"
                        "2. Run `ollama pull llama3.2` to download the model\n"
                        "3. Verify Ollama service is running"
                    )
                else:  # groq
                    st.sidebar.info(
                        "### **GROQ SETUP**\n\n"
                        "Before restarting, ensure your Groq API key is set:\n\n"
                        "1. Get your API key from [console.groq.com/keys](https://console.groq.com/keys)\n"
                        "2. Verify API key is in your .env file"
                    )
                
                # Log the change
                logger.info(f"Provider changed from {current_env_provider} to {selected_provider}")
                
                # Stop further execution to encourage restart
                st.stop()
            else:
                # Error updating .env
                st.sidebar.error(f"❌ Failed to update provider: {update_result.get('error', 'Unknown error')}")
        
        if col2.button("Cancel", key="cancel_provider"):
            # Reset the radio button and rerun
            st.session_state.provider_selector = current_env_provider
            st.rerun()
    
    # Check system status after provider is determined
    llm_status = check_system_status()
    
    # Get active provider - prioritize env file provider since it's the most up-to-date
    active_provider = current_env_provider
    
    if llm_status['status'] != 'connected':
        st.error("🚫 **System Not Ready**")
        st.markdown(f"**Issue:** {llm_status['message']}")
        
        if active_provider == "ollama":
            with st.expander("🔧 Ollama Setup Instructions"):
                st.markdown("""
                **Prerequisites:**
                1. Install Ollama from [ollama.ai](https://ollama.ai/download)
                2. Start Ollama service
                3. Pull required models:
                   ```
                   ollama pull llama3.2
                   ollama pull nomic-embed-text
                   ```
                4. Run the knowledge base setup:
                   ```
                   python setup_knowledge_base.py
                   ```
                """)
        elif active_provider == "groq":
            with st.expander("🔧 Groq Setup Instructions"):
                st.markdown("""
                **Prerequisites:**
                1. Get a Groq API key from [groq.com](https://console.groq.com/keys)
                2. Add your API key to the .env file:
                   ```
                   GROQ_API_KEY=your_api_key_here
                   ```
                3. Run the knowledge base setup:
                   ```
                   python setup_knowledge_base.py
                   ```
                """)
        return
    
    if active_provider == "ollama" and not llm_status.get('model_available', False):
        st.warning("⚠️ **Required Model Missing**")
        st.markdown(f"Please pull the required model: `ollama pull {settings.OLLAMA_MODEL_NAME}`")
        return
    
    # Initialize chatbot
    if not initialize_chatbot():
        return
    
    # Sidebar controls
    sidebar_controls()
    
    # Main chat interface
    st.markdown("### 💬 Chat with our Customer Service Bot")
    st.markdown("*Ask questions about our products, services, policies, or technical support.*")
    
    # Display chat messages
    display_chat_messages()
    
    # Handle user input
    handle_user_input()
    
    # Footer
    st.markdown("---")
    
    # Get the model name based on the active provider
    if settings.LLM_PROVIDER == "ollama":
        model_info = f"Ollama & {settings.OLLAMA_MODEL_NAME}"
    else:
        model_info = f"Groq & {settings.GROQ_MODEL_NAME}"
    
    st.markdown(
        f"<div style='text-align: center; color: #666; font-size: 0.8rem;'>"
        f"Powered by LangChain, {model_info} | Provider: {settings.LLM_PROVIDER.upper()} | "
        f"Session: {st.session_state.session_id or 'Not Started'}"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
