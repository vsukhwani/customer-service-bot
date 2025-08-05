from chatbot.core import CustomerServiceBot
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_refund_query():
    """Test the chatbot's response to a refund query."""
    print("\n=== Testing Refund Query ===")
    print("Initializing customer service bot...")
    
    # Create a new bot
    bot = CustomerServiceBot()
    
    # Test query
    query = "How do I get a refund?"
    print(f"\nUser query: {query}")
    print("-" * 50)
    
    # Process message
    response = bot.process_message(query)
    
    print("\nChatbot response:")
    print("-" * 50)
    print(response["response"])
    print("-" * 50)
    
    print("\nSession info:")
    print("-" * 50)
    session_info = bot.get_session_info()
    print(f"Session ID: {session_info['session_id']}")
    print(f"Knowledge base status: {session_info['knowledge_base']['status']}")
    print(f"Model: {session_info['model']}")
    
    return response

if __name__ == "__main__":
    test_refund_query()
