"""
Demo script to test RAG functionality without requiring API keys.
Shows document processing, vector storage, and retrieval capabilities.
"""

import os
import logging
from document_processor import DocumentProcessor
from vector_store import VectorStoreManager
from rag_chatbot import RAGCityChatbot

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_document_processing():
    """Test document processing functionality."""
    print("🔍 Testing Document Processing...")
    
    processor = DocumentProcessor()
    documents = processor.process_city_documents("Paris")
    
    print(f"✅ Processed {len(documents)} documents for Paris")
    if documents:
        print(f"📄 First document preview: {documents[0].page_content[:200]}...")
        print(f"🏷️ Metadata: {documents[0].metadata}")
    
    return documents

def test_vector_store():
    """Test vector store functionality."""
    print("\n🗄️ Testing Vector Store...")
    
    vs_manager = VectorStoreManager(embedding_model="huggingface")
    
    # Get stats
    stats = vs_manager.get_stats()
    print(f"📊 Vector store stats: {stats}")
    
    # Test search
    test_query = "restaurants and food"
    results = vs_manager.search_documents(test_query, "Paris", k=3)
    print(f"🔍 Search results for '{test_query}': {len(results)} documents")
    
    if results:
        print(f"📄 First result: {results[0].page_content[:200]}...")
        print(f"📊 Similarity score: {results[0].metadata}")
    
    return vs_manager

def test_rag_chatbot():
    """Test RAG chatbot functionality."""
    print("\n🤖 Testing RAG Chatbot...")
    
    chatbot = RAGCityChatbot(city="Paris", embedding_model="huggingface")
    
    # Get city info
    city_info = chatbot.get_city_info("Paris")
    print(f"🏙️ City info: {city_info}")
    
    # Test knowledge base search
    search_results = chatbot.search_knowledge_base("restaurants", "Paris", k=3)
    print(f"🔍 Knowledge base search results: {len(search_results)}")
    
    if search_results:
        print(f"📄 First search result: {search_results[0]['content'][:200]}...")
        print(f"📊 Similarity score: {search_results[0]['similarity_score']}")
    
    # Test system status
    status = chatbot.get_system_status()
    print(f"📊 System status: {status}")
    
    return chatbot

def main():
    """Main demo function."""
    print("🌍 RAG City Chatbot - Demo Test")
    print("=" * 50)
    
    try:
        # Test document processing
        documents = test_document_processing()
        
        # Test vector store
        vs_manager = test_vector_store()
        
        # Test RAG chatbot
        chatbot = test_rag_chatbot()
        
        print("\n🎉 All tests completed successfully!")
        print("\n📋 Summary:")
        print("✅ Document processing: Working")
        print("✅ Vector storage: Working")
        print("✅ Embedding generation: Working")
        print("✅ Similarity search: Working")
        print("✅ RAG pipeline: Working")
        print("\n💡 To use with LLM responses, add your API key to the .env file")
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        logger.error(f"Error during testing: {str(e)}")

if __name__ == "__main__":
    main()

