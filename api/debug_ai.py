import sys
import os

# Ensure we can import from current directory
sys.path.append(os.getcwd())

from agents.impl import CategorizerAgent
from config import get_settings

def test_ai():
    print("--- Debugging AI Configuration ---")
    settings = get_settings()
    print(f"Provider: {settings.ai_provider}")
    print(f"Ollama URL: {settings.ollama_url}")
    print(f"OpenAI Key Present: {bool(settings.openai_api_key)}")
    
    print("\n--- Testing Categorization ---")
    try:
        agent = CategorizerAgent()
        print(f"Agent Model: {agent.model}")
        
        test_text = "Buy milk and eggs"
        print(f"Input: '{test_text}'")
        
        category = agent.categorize(test_text)
        print(f"Result: {category}")
        
        if category == "Shopping":
            print("✅ SUCCESS: AI is working.")
        else:
            print(f"⚠️ FAILURE: Unexpected category '{category}' (Expected 'Shopping').")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai()
