"""Streamlit web application for the customer service chatbot."""

import streamlit as st
import logging
import sys
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from chatbot import CustomerServiceBot
from chatbot.memory import ConversationMemory
from config.settings import settings
from utils.helpers import check_ollama_connection, get_system_status

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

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
    ollama_status = status['ollama']
    
    st.sidebar.markdown("### 🔧 System Status")
    
    # Ollama status
    if ollama_status['status'] == 'connected':
        status_color = "status-online"
        status_text = "✅ Connected"
        model_available = ollama_status.get('model_available', False)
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
    
    # Model information
    st.sidebar.markdown(f"**Model:** {settings.MODEL_NAME}")
    st.sidebar.markdown(f"**Temperature:** {settings.TEMPERATURE}")
    
    return ollama_status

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
                    error_msg = "I apologize, but I'm experiencing technical difficulties. Please try again."
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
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
    
    # Check system status
    ollama_status = check_system_status()
    
    # Check if system is ready
    if ollama_status['status'] != 'connected':
        st.error("🚫 **System Not Ready**")
        st.markdown(f"**Issue:** {ollama_status['message']}")
        
        with st.expander("🔧 Setup Instructions"):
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
        return
    
    if not ollama_status.get('model_available', False):
        st.warning("⚠️ **Required Model Missing**")
        st.markdown(f"Please pull the required model: `ollama pull {settings.MODEL_NAME}`")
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
    st.markdown(
        f"<div style='text-align: center; color: #666; font-size: 0.8rem;'>"
        f"Powered by LangChain, Ollama & Llama3.2 | Session: {st.session_state.session_id or 'Not Started'}"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
