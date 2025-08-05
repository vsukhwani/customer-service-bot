from chatbot.knowledge_base import KnowledgeBase
import time
import sys
import os

print("Rebuilding knowledge base...")
print("=" * 60)

# Initialize knowledge base
kb = KnowledgeBase()

# Reset the knowledge base
kb.reset_knowledge_base()

# Run setup script to reload documents
print("Running setup script to reload knowledge base...")
os.system("python setup_knowledge_base.py")

print("Knowledge base rebuilding complete.")
print("Waiting 5 seconds for indexing to complete...")
time.sleep(5)

# Test query for billing history
query = 'How do I view my billing history?'
print(f'\nTesting query: "{query}"')
print('=' * 60)

# Get context for the query
context = kb.get_context_for_query(query)
print("Context for RAG:")
print('-' * 60)
print(context)
print('-' * 60)
