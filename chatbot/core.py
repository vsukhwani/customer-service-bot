"""Core customer service chatbot implementation."""

import logging
import random
from typing import Dict, Any, Optional, List

from langchain.chains import ConversationChain
from langchain.prompts import PromptTemplate
from langchain.llms.base import BaseLLM

# Import LLM providers
from langchain_ollama import OllamaLLM
try:
    from langchain_groq import ChatGroq
except ImportError:
    ChatGroq = None

from .knowledge_base import KnowledgeBase
from .memory import ConversationMemory
from .prompts import (
    SYSTEM_PROMPT, 
    CONVERSATION_CONTEXT_TEMPLATE, 
    RAG_PROMPT_TEMPLATE,
    GREETING_MESSAGES,
    ESCALATION_KEYWORDS,
    ESCALATION_MESSAGE
)
from config.settings import settings

logger = logging.getLogger(__name__)

class CustomerServiceBot:
    """Main customer service chatbot class."""
    
    def __init__(self, session_id: str = None):
        """Initialize the customer service bot."""
        self.session_id = session_id
        
        # Initialize LLM based on provider setting
        self.llm = self._initialize_llm()
        
        # Initialize components
        self.knowledge_base = KnowledgeBase()
        self.memory = ConversationMemory(session_id=session_id)
        
        # Set up conversation chain
        self._setup_conversation_chain()
        
        # Bot state
        self.is_initialized = True
        
        logger.info(f"CustomerServiceBot initialized for session: {self.memory.session_id} using {settings.LLM_PROVIDER} provider")
    
    def _initialize_llm(self) -> BaseLLM:
        """Initialize the LLM based on the provider setting."""
        if settings.LLM_PROVIDER == "ollama":
            try:
                return OllamaLLM(
                    base_url=settings.OLLAMA_BASE_URL,
                    model=settings.OLLAMA_MODEL_NAME,
                    temperature=settings.TEMPERATURE,
                    num_predict=settings.MAX_TOKENS,
                )
            except Exception as e:
                logger.error(f"Failed to initialize Ollama LLM: {str(e)}")
                raise
                
        elif settings.LLM_PROVIDER == "groq":
            if not ChatGroq:
                raise ImportError(
                    "ChatGroq is not available. Please install langchain-groq: pip install langchain-groq"
                )
            if not settings.GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY not set in environment variables")
            
            try:
                # Test the Groq API key by making a simple request
                logger.info(f"Initializing Groq with model: {settings.GROQ_MODEL_NAME}")
                groq_llm = ChatGroq(
                    temperature=settings.TEMPERATURE,
                    groq_api_key=settings.GROQ_API_KEY,
                    model_name=settings.GROQ_MODEL_NAME,
                    max_tokens=settings.MAX_TOKENS,
                )
                
                # Return the initialized LLM
                return groq_llm
                
            except Exception as e:
                logger.error(f"Failed to initialize Groq LLM: {str(e)}")
                raise
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")
    
    def _setup_conversation_chain(self) -> None:
        """Set up the conversation chain with memory and prompts."""
        prompt = PromptTemplate(
            template=f"{SYSTEM_PROMPT}\n\n{CONVERSATION_CONTEXT_TEMPLATE}",
            input_variables=["chat_history", "human_input"]
        )
        
        self.conversation_chain = ConversationChain(
            llm=self.llm,
            prompt=prompt,
            memory=self.memory.memory,
            verbose=True,
            input_key="human_input"
        )
    
    def _check_for_escalation(self, user_input: str) -> bool:
        """Check if the user is requesting escalation to a human agent."""
        user_input_lower = user_input.lower()
        return any(keyword in user_input_lower for keyword in ESCALATION_KEYWORDS)
    
    def _get_greeting_message(self) -> str:
        """Get a random greeting message."""
        return random.choice(GREETING_MESSAGES)
    
    def _get_knowledge_base_context(self, query: str) -> str:
        """Get relevant context from the knowledge base."""
        try:
            # Special case handling for common queries
            query_lower = query.lower()
            
            if "billing history" in query_lower or "view bill" in query_lower:
                # Direct query for billing history information
                billing_context = self.knowledge_base.get_context_for_query("billing history view account settings")
                if billing_context and "No relevant information" not in billing_context:
                    return billing_context
                    
            if "refund" in query_lower or "money back" in query_lower:
                # Direct query for refund information
                refund_context = self.knowledge_base.get_context_for_query("refund policy money back guarantee")
                if refund_context and "No relevant information" not in refund_context:
                    return refund_context
                    
            # Regular query for other cases
            return self.knowledge_base.get_context_for_query(query)
        except Exception as e:
            logger.error(f"Error retrieving knowledge base context: {str(e)}")
            return ""
    
    def _generate_rag_response(self, user_input: str) -> str:
        """Generate a response using RAG (Retrieval-Augmented Generation)."""
        try:
            # Get relevant context from knowledge base
            context = self._get_knowledge_base_context(user_input)
            
            if not context or context == "No relevant information found in knowledge base.":
                # Fall back to conversation without RAG
                return self._generate_conversation_response(user_input)
            
            # Create RAG prompt
            rag_prompt = PromptTemplate(
                template=RAG_PROMPT_TEMPLATE,
                input_variables=["context", "question"]
            )
            
            # Generate response using LLM with context
            formatted_prompt = rag_prompt.format(context=context, question=user_input)
            
            try:
                # Try invoking the model with the modern method first
                if hasattr(self.llm, "invoke"):
                    response = self.llm.invoke(formatted_prompt)
                    if hasattr(response, "content"):
                        return response.content.strip()
                    else:
                        return str(response).strip()
                # Fall back to call method
                else:
                    response = self.llm(formatted_prompt)
                    if isinstance(response, str):
                        return response.strip()
                    elif hasattr(response, "content"):
                        return response.content.strip()
                    else:
                        return str(response).strip()
            except Exception as e:
                logger.error(f"LLM call error: {str(e)}")
                # Fall back to conversation response
                return self._generate_conversation_response(user_input)
                
        except Exception as e:
            logger.error(f"Error generating RAG response: {str(e)}")
            return self._generate_conversation_response(user_input)
    
    def _generate_conversation_response(self, user_input: str) -> str:
        """Generate a response using conversation chain."""
        try:
            response = self.conversation_chain.predict(human_input=user_input)
            return response.strip()
        except Exception as e:
            logger.error(f"Error generating conversation response: {e}")
            return "I apologize, but I'm experiencing technical difficulties. Please try again or contact our support team for assistance."
    
    def process_message(self, user_input: str) -> Dict[str, Any]:
        """Process a user message and return a response."""
        if not user_input.strip():
            return {
                "response": "I'd be happy to help! Please let me know what you need assistance with.",
                "session_id": self.memory.session_id,
                "escalation_requested": False
            }
        
        # Check for escalation request
        escalation_requested = self._check_for_escalation(user_input)
        
        if escalation_requested:
            response = ESCALATION_MESSAGE
            # Initialize kb_info for escalation path
            kb_info = {"status": "not_used"}
        else:
            # Initialize kb_info with a default value
            kb_info = {"status": "error"}
            
            try:
                # Generate response using RAG if knowledge base is available
                kb_info = self.knowledge_base.get_collection_info()
                if kb_info.get("status") == "ready":
                    response = self._generate_rag_response(user_input)
                else:
                    response = self._generate_conversation_response(user_input)
            except Exception as e:
                logger.error(f"Error generating response: {str(e)}")
                # Fall back to conversation response
                response = self._generate_conversation_response(user_input)
        
        # Add messages to memory
        self.memory.add_user_message(user_input)
        self.memory.add_ai_message(response)
        
        return {
            "response": response,
            "session_id": self.memory.session_id,
            "escalation_requested": escalation_requested,
            "knowledge_base_used": kb_info.get("status") == "ready" and not escalation_requested
        }
    
    def get_greeting(self) -> Dict[str, Any]:
        """Get an initial greeting message."""
        greeting = self._get_greeting_message()
        
        # Add greeting to memory
        self.memory.add_ai_message(greeting)
        
        return {
            "response": greeting,
            "session_id": self.memory.session_id,
            "is_greeting": True
        }
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history in a formatted way."""
        messages = self.memory.get_chat_history()
        history = []
        
        for message in messages:
            if hasattr(message, "content"):
                message_type = "user" if message.__class__.__name__ == "HumanMessage" else "assistant"
                history.append({
                    "role": message_type,
                    "content": message.content
                })
        
        return history
    
    def clear_conversation(self) -> None:
        """Clear the current conversation."""
        self.memory.clear_memory()
        logger.info(f"Cleared conversation for session: {self.memory.session_id}")
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get information about the current session."""
        conversation_summary = self.memory.get_conversation_summary()
        kb_info = self.knowledge_base.get_collection_info()
        
        return {
            "session_id": self.memory.session_id,
            "conversation": conversation_summary,
            "knowledge_base": kb_info,
            "model": settings.MODEL_NAME,
            "status": "ready" if self.is_initialized else "initializing"
        }
    
    @classmethod
    def create_new_session(cls) -> "CustomerServiceBot":
        """Create a new chatbot session."""
        return cls()
    
    @classmethod
    def load_session(cls, session_id: str) -> Optional["CustomerServiceBot"]:
        """Load an existing chatbot session."""
        try:
            return cls(session_id=session_id)
        except Exception as e:
            logger.error(f"Error loading session {session_id}: {e}")
            return None
