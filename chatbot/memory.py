"""Conversation memory management for maintaining chat context."""

import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage

from config.settings import settings

logger = logging.getLogger(__name__)

class ConversationMemory:
    """Manages conversation memory and persistence."""
    
    def __init__(self, session_id: str = None):
        """Initialize conversation memory."""
        self.session_id = session_id or self._generate_session_id()
        self.memory = ConversationBufferWindowMemory(
            k=settings.MAX_CONVERSATION_LENGTH,
            return_messages=True,
            memory_key="chat_history"
        )
        
        # Ensure conversations directory exists
        self.conversations_dir = Path(settings.CONVERSATIONS_PATH)
        self.conversations_dir.mkdir(parents=True, exist_ok=True)
        
        # Load existing conversation if available
        self._load_conversation()
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"session_{timestamp}"
    
    def _get_conversation_file(self) -> Path:
        """Get the file path for storing this conversation."""
        return self.conversations_dir / f"{self.session_id}.json"
    
    def _load_conversation(self) -> None:
        """Load existing conversation from file."""
        conversation_file = self._get_conversation_file()
        
        if not conversation_file.exists():
            return
        
        try:
            with open(conversation_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Restore messages to memory
            for msg_data in data.get("messages", []):
                if msg_data["type"] == "human":
                    message = HumanMessage(content=msg_data["content"])
                elif msg_data["type"] == "ai":
                    message = AIMessage(content=msg_data["content"])
                else:
                    continue
                
                self.memory.chat_memory.add_message(message)
            
            logger.info(f"Loaded conversation {self.session_id} with {len(data.get('messages', []))} messages")
            
        except Exception as e:
            logger.error(f"Error loading conversation {self.session_id}: {e}")
    
    def _save_conversation(self) -> None:
        """Save current conversation to file."""
        try:
            messages = []
            for message in self.memory.chat_memory.messages:
                if isinstance(message, HumanMessage):
                    msg_type = "human"
                elif isinstance(message, AIMessage):
                    msg_type = "ai"
                else:
                    continue
                
                messages.append({
                    "type": msg_type,
                    "content": message.content,
                    "timestamp": datetime.now().isoformat()
                })
            
            conversation_data = {
                "session_id": self.session_id,
                "created_at": datetime.now().isoformat(),
                "message_count": len(messages),
                "messages": messages
            }
            
            conversation_file = self._get_conversation_file()
            with open(conversation_file, 'w', encoding='utf-8') as f:
                json.dump(conversation_data, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Saved conversation {self.session_id}")
            
        except Exception as e:
            logger.error(f"Error saving conversation {self.session_id}: {e}")
    
    def add_user_message(self, message: str) -> None:
        """Add a user message to the conversation."""
        self.memory.chat_memory.add_user_message(message)
        self._save_conversation()
    
    def add_ai_message(self, message: str) -> None:
        """Add an AI message to the conversation."""
        self.memory.chat_memory.add_ai_message(message)
        self._save_conversation()
    
    def get_chat_history(self) -> List[BaseMessage]:
        """Get the chat history as a list of messages."""
        return self.memory.chat_memory.messages
    
    def get_chat_history_string(self) -> str:
        """Get the chat history as a formatted string."""
        messages = self.get_chat_history()
        if not messages:
            return "No previous conversation."
        
        history_parts = []
        for message in messages:
            if isinstance(message, HumanMessage):
                history_parts.append(f"Customer: {message.content}")
            elif isinstance(message, AIMessage):
                history_parts.append(f"Agent: {message.content}")
        
        return "\n".join(history_parts)
    
    def get_memory_variables(self) -> Dict[str, Any]:
        """Get memory variables for use in prompts."""
        return self.memory.load_memory_variables({})
    
    def clear_memory(self) -> None:
        """Clear the conversation memory."""
        self.memory.clear()
        self._save_conversation()
        logger.info(f"Cleared memory for session {self.session_id}")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation."""
        messages = self.get_chat_history()
        
        user_messages = [msg for msg in messages if isinstance(msg, HumanMessage)]
        ai_messages = [msg for msg in messages if isinstance(msg, AIMessage)]
        
        return {
            "session_id": self.session_id,
            "total_messages": len(messages),
            "user_messages": len(user_messages),
            "ai_messages": len(ai_messages),
            "last_activity": datetime.now().isoformat() if messages else None
        }
    
    @classmethod
    def list_conversations(cls) -> List[Dict[str, Any]]:
        """List all saved conversations."""
        conversations_dir = Path(settings.CONVERSATIONS_PATH)
        if not conversations_dir.exists():
            return []
        
        conversations = []
        for file_path in conversations_dir.glob("*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                conversations.append({
                    "session_id": data.get("session_id"),
                    "created_at": data.get("created_at"),
                    "message_count": data.get("message_count", 0),
                    "file_path": str(file_path)
                })
            except Exception as e:
                logger.error(f"Error reading conversation file {file_path}: {e}")
        
        # Sort by creation date, newest first
        conversations.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return conversations
    
    @classmethod
    def load_conversation(cls, session_id: str) -> Optional["ConversationMemory"]:
        """Load a specific conversation by session ID."""
        try:
            memory = cls(session_id=session_id)
            return memory
        except Exception as e:
            logger.error(f"Error loading conversation {session_id}: {e}")
            return None
