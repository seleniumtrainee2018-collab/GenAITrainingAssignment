"""
Test script to verify offline mode works correctly.
"""

import os
from config import Config

def test_offline_mode():
    """Test that offline mode is properly configured."""
    
    print("🧪 Testing offline mode configuration...")
    
    # Test 1: Check OFFLINE_MODE setting
    print(f"📋 OFFLINE_MODE: {Config.OFFLINE_MODE}")
    
    # Test 2: Check if API keys are required
    if Config.OFFLINE_MODE:
        print("✅ Running in offline mode - no API keys needed")
    else:
        print("⚠️  Running in online mode - API keys may be required")
    
    # Test 3: Test vector store initialization
    try:
        from vector_store import VectorStoreManager
        print("🔍 Testing vector store with HuggingFace embeddings...")
        vs_manager = VectorStoreManager(embedding_model="huggingface")
        print("✅ Vector store initialized successfully")
    except Exception as e:
        print(f"❌ Vector store error: {e}")
        return False
    
    # Test 4: Test local LLM initialization
    try:
        from local_llm import LocalLLMManager
        print("🤖 Testing local LLM...")
        llm_manager = LocalLLMManager()
        print("✅ Local LLM initialized successfully")
    except Exception as e:
        print(f"❌ Local LLM error: {e}")
        return False
    
    # Test 5: Test full chatbot initialization
    try:
        from rag_chatbot import RAGCityChatbot
        print("🌍 Testing full chatbot...")
        chatbot = RAGCityChatbot(city="Paris", embedding_model="huggingface")
        print("✅ Chatbot initialized successfully")
        
        # Test a simple query
        response = chatbot.chat("What are good restaurants?", "Paris")
        print(f"💬 Test response: {response[:100]}...")
        
    except Exception as e:
        print(f"❌ Chatbot error: {e}")
        return False
    
    print("\n🎉 All tests passed! The chatbot is ready for offline use.")
    return True

if __name__ == "__main__":
    test_offline_mode()

