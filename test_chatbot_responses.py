from chatbot.core import CustomerServiceBot
import logging
import time

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_chatbot_responses():
    """Test the chatbot's response to various queries and diagnose errors."""
    print("\n=== Testing Chatbot Response Generation ===")
    print("Initializing customer service bot...")
    
    # Create a new bot
    bot = CustomerServiceBot()
    
    # Test queries
    test_queries = [
        "Hello, how are you?",
        "What are your business hours?",
        "Tell me about your subscription plans",
        "How do I reset my password?",
        "How do I view my billing history?",
        "Can I speak to a human representative?"
    ]
    
    for query in test_queries:
        print(f"\nUser query: {query}")
        print("-" * 50)
        
        try:
            # Process message with extra debug info
            start_time = time.time()
            response = bot.process_message(query)
            end_time = time.time()
            
            print(f"Response time: {end_time - start_time:.2f} seconds")
            print(f"Knowledge base used: {response.get('knowledge_base_used', False)}")
            print(f"Escalation requested: {response.get('escalation_requested', False)}")
            
            print("\nChatbot response:")
            print("-" * 50)
            print(response["response"])
            print("-" * 50)
        except Exception as e:
            print(f"ERROR processing query: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print("\nSession info:")
    print("-" * 50)
    session_info = bot.get_session_info()
    print(f"Session ID: {session_info['session_id']}")
    print(f"Knowledge base status: {session_info['knowledge_base']['status']}")
    print(f"Model: {session_info['model']}")

if __name__ == "__main__":
    test_chatbot_responses()
