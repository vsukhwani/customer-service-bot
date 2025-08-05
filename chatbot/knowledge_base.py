"""Knowledge base management using ChromaDB for vector storage and retrieval."""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
except ImportError:
    print("ChromaDB not installed. Installing now...")
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "chromadb"])
    import chromadb
    from chromadb.config import Settings as ChromaSettings

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.embeddings.base import Embeddings
from langchain_community.document_loaders import (
    TextLoader, 
    PDFMinerLoader, 
    CSVLoader,
    DirectoryLoader
)
from langchain_ollama import OllamaEmbeddings
try:
    from langchain_groq import GroqEmbeddings
except ImportError:
    GroqEmbeddings = None

# Fallback embeddings
from langchain_community.embeddings import FakeEmbeddings

# Try to import HuggingFaceEmbeddings - we'll check again when needed
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    HUGGINGFACE_AVAILABLE = True
except ImportError:
    HUGGINGFACE_AVAILABLE = False
    HuggingFaceEmbeddings = None

from config.settings import settings

logger = logging.getLogger(__name__)

class KnowledgeBase:
    """Manages the knowledge base for customer service information."""
    
    def _initialize_embeddings(self) -> Embeddings:
        """Initialize embeddings based on the provider setting."""
        if settings.LLM_PROVIDER == "ollama":
            return OllamaEmbeddings(
                base_url=settings.OLLAMA_BASE_URL,
                model="nomic-embed-text"  # Use a smaller embedding model
            )
        elif settings.LLM_PROVIDER == "groq":
            if not settings.GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY not set in environment variables")
                
            # Try to use Groq embeddings if available
            if GroqEmbeddings:
                try:
                    return GroqEmbeddings(
                        groq_api_key=settings.GROQ_API_KEY,
                        model_name=settings.GROQ_MODEL_NAME
                    )
                except Exception as e:
                    logger.warning(f"Failed to initialize GroqEmbeddings: {str(e)}. Falling back to HuggingFaceEmbeddings.")
            
            # Try HuggingFaceEmbeddings first, then fall back to FakeEmbeddings if that fails
            if HUGGINGFACE_AVAILABLE:
                try:
                    logger.info("Attempting to use HuggingFaceEmbeddings as fallback")
                    
                    # Explicitly try importing sentence_transformers to diagnose import issues
                    try:
                        import sentence_transformers
                        logger.info(f"sentence_transformers version: {sentence_transformers.__version__}")
                    except ImportError as st_import_error:
                        logger.warning(f"Could not import sentence_transformers: {st_import_error}")
                        
                    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
                    
                    # Test the embeddings with a simple query to ensure they work
                    try:
                        test_result = embeddings.embed_query("test")
                        logger.info(f"HuggingFaceEmbeddings successfully tested: {len(test_result)} dimensions")
                        return embeddings
                    except Exception as test_error:
                        logger.warning(f"HuggingFaceEmbeddings test failed: {str(test_error)}")
                        raise
                        
                except Exception as e:
                    logger.warning(f"HuggingFaceEmbeddings failed: {str(e)}. Using FakeEmbeddings instead.")
            else:
                logger.warning("HuggingFaceEmbeddings not available (import failed)")
            
            # Final fallback to FakeEmbeddings
            logger.info("Using FakeEmbeddings as fallback for embeddings")
            return FakeEmbeddings(size=768)
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")
    
    def __init__(self):
        """Initialize the knowledge base with ChromaDB."""
        # Initialize embeddings based on provider
        self.embeddings = self._initialize_embeddings()
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=settings.VECTOR_DB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(
                name=settings.COLLECTION_NAME
            )
            logger.info(f"Loaded existing collection: {settings.COLLECTION_NAME}")
        except Exception:
            self.collection = self.chroma_client.create_collection(
                name=settings.COLLECTION_NAME,
                metadata={"description": "Customer service knowledge base"}
            )
            logger.info(f"Created new collection: {settings.COLLECTION_NAME}")
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
    
    def load_documents(self, data_path: str) -> List[Document]:
        """Load documents from the specified directory."""
        if not os.path.exists(data_path):
            logger.warning(f"Data path does not exist: {data_path}")
            return []
        
        documents = []
        
        # Load different file types
        loaders = [
            DirectoryLoader(
                data_path,
                glob="**/*.txt",
                loader_cls=TextLoader,
                show_progress=True
            ),
            DirectoryLoader(
                data_path,
                glob="**/*.md",
                loader_cls=TextLoader,
                show_progress=True
            ),
            DirectoryLoader(
                data_path,
                glob="**/*.csv",
                loader_cls=CSVLoader,
                show_progress=True
            )
        ]
        
        for loader in loaders:
            try:
                docs = loader.load()
                documents.extend(docs)
                logger.info(f"Loaded {len(docs)} documents with {loader.__class__.__name__}")
            except Exception as e:
                logger.error(f"Error loading documents with {loader.__class__.__name__}: {e}")
        
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into smaller chunks."""
        if not documents:
            return []
        
        split_docs = self.text_splitter.split_documents(documents)
        logger.info(f"Split {len(documents)} documents into {len(split_docs)} chunks")
        return split_docs
    
    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to the knowledge base."""
        if not documents:
            logger.warning("No documents to add")
            return
        
        # Split documents into chunks
        split_docs = self.split_documents(documents)
        
        # Prepare data for ChromaDB
        texts = [doc.page_content for doc in split_docs]
        metadatas = [doc.metadata for doc in split_docs]
        ids = [f"doc_{i}" for i in range(len(split_docs))]
        
        # Generate embeddings using Ollama
        try:
            embeddings_list = []
            for text in texts:
                embedding = self.embeddings.embed_query(text)
                embeddings_list.append(embedding)
            
            # Add to ChromaDB
            self.collection.add(
                embeddings=embeddings_list,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully added {len(split_docs)} document chunks to knowledge base")
            
        except Exception as e:
            logger.error(f"Error adding documents to knowledge base: {e}")
            raise
    
    def search(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """Search the knowledge base for relevant information."""
        try:
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    formatted_results.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results["distances"] else 0.0
                    })
            
            logger.info(f"Found {len(formatted_results)} relevant documents for query: {query[:50]}...")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []
    
    def get_context_for_query(self, query: str, max_context_length: int = 2000) -> str:
        """Get relevant context for a query, formatted as a string."""
        search_results = self.search(query)
        
        if not search_results:
            return "No relevant information found in knowledge base."
        
        context_parts = []
        total_length = 0
        
        for result in search_results:
            content = result["content"]
            if total_length + len(content) < max_context_length:
                context_parts.append(content)
                total_length += len(content)
            else:
                # Add partial content if it fits
                remaining_space = max_context_length - total_length
                if remaining_space > 100:  # Only add if meaningful space remains
                    context_parts.append(content[:remaining_space] + "...")
                break
        
        return "\n\n".join(context_parts)
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the current collection."""
        try:
            count = self.collection.count()
            return {
                "name": settings.COLLECTION_NAME,
                "document_count": count,
                "status": "ready" if count > 0 else "empty"
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {"name": settings.COLLECTION_NAME, "status": "error", "error": str(e)}
    
    def reset_knowledge_base(self) -> None:
        """Reset the knowledge base by deleting and recreating the collection."""
        try:
            self.chroma_client.delete_collection(name=settings.COLLECTION_NAME)
            self.collection = self.chroma_client.create_collection(
                name=settings.COLLECTION_NAME,
                metadata={"description": "Customer service knowledge base"}
            )
            logger.info("Knowledge base reset successfully")
        except Exception as e:
            logger.error(f"Error resetting knowledge base: {e}")
            raise
