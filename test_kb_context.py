from chatbot.knowledge_base import KnowledgeBase

# Initialize knowledge base
kb = KnowledgeBase()

# Test query for billing history
query = 'How do I view my billing history?'
print(f'Testing query: "{query}"')
print('=' * 60)

# Get context for the query
context = kb.get_context_for_query(query)
print("Context for RAG:")
print('-' * 60)
print(context)
print('-' * 60)
