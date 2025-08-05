import sys
from chatbot import CustomerServiceBot
from chatbot.core import logger
import logging

# Set logging level to debug
logger.setLevel(logging.DEBUG)
# Add console handler
handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# Test specific question from FAQ
print('Testing specific FAQ question: How do I view my billing history?')
print('=' * 60)

try:
    # Initialize bot
    bot = CustomerServiceBot()
    print('Using provider:', bot.llm.__class__.__name__)
    
    # Process the question with verbose logging
    print('\nProcessing question...')
    
    # Get context
    context = bot.knowledge_base.get_context_for_query('How do I view my billing history?')
    print('\nContext from knowledge base:')
    print(context[:300] + '...')  # Show first 300 chars
    
    # Generate response
    response = bot.process_message('How do I view my billing history?')
    
    print('\nChatbot response:')
    print('-' * 60)
    print(response['response'])
    print('-' * 60)
    
    print('\nSession ID:', response['session_id'])
    print('Escalation requested:', response['escalation_requested'])
    print('Knowledge base used:', response.get('knowledge_base_used', False))
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc(file=sys.stdout)
