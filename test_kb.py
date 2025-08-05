from chatbot.knowledge_base import KnowledgeBase

# Initialize knowledge base
kb = KnowledgeBase()

# Test query for billing history
query = 'How do I view my billing history?'
print(f'Testing query: "{query}"')
print('=' * 60)

# Search the knowledge base
results = kb.search(query)
print(f'Found {len(results)} results:')

for i, doc in enumerate(results):
    print(f'\nDocument {i+1}:')
    # Handle different result formats
    if hasattr(doc, 'page_content'):
        print('Content:', doc.page_content)
        print('Source:', doc.metadata.get('source', 'Unknown'))
    elif isinstance(doc, dict):
        print('Content:', doc.get('page_content', doc.get('content', 'No content')))
        print('Source:', doc.get('source', doc.get('metadata', {}).get('source', 'Unknown')))
    else:
        print('Document type:', type(doc))
        print('Document repr:', repr(doc))
