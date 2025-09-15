"""
Main RAG chatbot implementation that integrates all components.
Handles document processing, vector storage, and LLM integration.
"""

import logging
from typing import List, Dict, Optional, Tuple
import os
from datetime import datetime

from document_processor import DocumentProcessor
from vector_store import VectorStoreManager
from llm_integration import LLMManager, ChatManager, ChatMessage
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGCityChatbot:
    """Main RAG-based city chatbot class."""
    
    def __init__(self, 
                 city: str = None,
                 llm_provider: str = "openai",
                 embedding_model: str = "openai"):
        """Initialize the RAG chatbot.
        
        Args:
            city: Default city for the chatbot
            llm_provider: LLM provider ("openai" or "anthropic")
            embedding_model: Embedding model ("openai" or "huggingface")
        """
        self.city = city or Config.DEFAULT_CITY
        self.llm_provider = llm_provider
        self.embedding_model = embedding_model
        
        # Initialize components
        self.document_processor = DocumentProcessor()
        self.vector_store_manager = VectorStoreManager(embedding_model=embedding_model)
        self.llm_manager = LLMManager(provider=llm_provider)
        self.chat_manager = ChatManager(self.llm_manager)
        
        # Set city context
        self.chat_manager.set_city(self.city)
        
        # Initialize city data if not already present
        self._initialize_city_data()
        
        logger.info(f"RAGCityChatbot initialized for city: {self.city}")
    
    def _initialize_city_data(self) -> None:
        """Initialize data for the current city if not already present."""
        try:
            # Check if city data exists in vector store
            existing_cities = self.vector_store_manager.get_available_cities()
            
            if self.city not in existing_cities:
                logger.info(f"Initializing data for city: {self.city}")
                self.load_city_data(self.city)
            else:
                logger.info(f"City data already exists for: {self.city}")
                
        except Exception as e:
            logger.error(f"Error initializing city data: {str(e)}")
    
    def load_city_data(self, city: str, urls: Optional[List[str]] = None) -> bool:
        """Load and process data for a specific city.
        
        Args:
            city: City name
            urls: Optional list of URLs to include
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Loading data for city: {city}")
            
            # Process documents
            documents = self.document_processor.process_city_documents(city, urls)
            
            if not documents:
                logger.warning(f"No documents found for city: {city}")
                return False
            
            # Add to vector store
            success = self.vector_store_manager.add_documents(documents, city)
            
            if success:
                logger.info(f"Successfully loaded {len(documents)} documents for {city}")
                return True
            else:
                logger.error(f"Failed to add documents to vector store for {city}")
                return False
                
        except Exception as e:
            logger.error(f"Error loading city data: {str(e)}")
            return False
    
    def chat(self, query: str, city: str = None) -> str:
        """Chat with the bot about a specific city.
        
        Args:
            query: User's question
            city: Optional city override
            
        Returns:
            Bot's response
        """
        try:
            # Use provided city or default
            current_city = city or self.city
            
            # Update city context if changed
            if current_city != self.city:
                self.city = current_city
                self.chat_manager.set_city(current_city)
            
            # Search for relevant documents
            context_docs = self.vector_store_manager.search_documents(
                query=query,
                city=current_city,
                k=5
            )
            
            # Generate response
            response = self.chat_manager.get_response(query, context_docs)
            
            logger.info(f"Generated response for query: {query[:50]}...")
            return response
            
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return f"I apologize, but I encountered an error while processing your request: {str(e)}"
    
    def get_city_info(self, city: str = None) -> Dict:
        """Get information about available data for a city.
        
        Args:
            city: City name (uses current city if not provided)
            
        Returns:
            Dictionary with city information
        """
        current_city = city or self.city
        
        try:
            # Get documents for the city
            documents = self.vector_store_manager.get_city_documents(current_city)
            
            # Get vector store stats
            stats = self.vector_store_manager.get_stats()
            
            info = {
                "city": current_city,
                "document_count": len(documents),
                "total_documents": stats.get("total_documents", 0),
                "available_cities": self.vector_store_manager.get_available_cities(),
                "llm_info": self.llm_manager.get_model_info(),
                "chat_history_length": len(self.chat_manager.get_chat_history())
            }
            
            return info
            
        except Exception as e:
            logger.error(f"Error getting city info: {str(e)}")
            return {"error": str(e)}
    
    def switch_city(self, new_city: str) -> bool:
        """Switch to a different city.
        
        Args:
            new_city: New city name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if city data exists
            available_cities = self.vector_store_manager.get_available_cities()
            
            if new_city not in available_cities:
                logger.info(f"Loading data for new city: {new_city}")
                success = self.load_city_data(new_city)
                if not success:
                    return False
            
            # Update city context
            self.city = new_city
            self.chat_manager.set_city(new_city)
            
            logger.info(f"Switched to city: {new_city}")
            return True
            
        except Exception as e:
            logger.error(f"Error switching city: {str(e)}")
            return False
    
    def add_web_sources(self, city: str, urls: List[str]) -> bool:
        """Add web sources for a city.
        
        Args:
            city: City name
            urls: List of URLs to add
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Adding web sources for {city}: {len(urls)} URLs")
            
            # Process web documents
            documents = self.document_processor.load_web_documents(urls, city)
            
            if not documents:
                logger.warning("No web documents could be loaded")
                return False
            
            # Split documents
            split_docs = self.document_processor.split_documents(documents)
            
            # Add to vector store
            success = self.vector_store_manager.add_documents(split_docs, city)
            
            if success:
                logger.info(f"Successfully added {len(split_docs)} web document chunks for {city}")
                return True
            else:
                logger.error("Failed to add web documents to vector store")
                return False
                
        except Exception as e:
            logger.error(f"Error adding web sources: {str(e)}")
            return False
    
    def get_chat_history(self) -> List[ChatMessage]:
        """Get the current chat history.
        
        Returns:
            List of chat messages
        """
        return self.chat_manager.get_chat_history()
    
    def clear_chat_history(self) -> None:
        """Clear the chat history."""
        self.chat_manager.clear_history()
        logger.info("Chat history cleared")
    
    def search_knowledge_base(self, query: str, city: str = None, k: int = 5) -> List[Dict]:
        """Search the knowledge base for relevant information.
        
        Args:
            query: Search query
            city: Optional city filter
            k: Number of results to return
            
        Returns:
            List of search results with metadata
        """
        try:
            current_city = city or self.city
            
            # Search with scores
            results = self.vector_store_manager.search_with_scores(
                query=query,
                city=current_city,
                k=k
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "similarity_score": score,
                    "source": doc.metadata.get("source", "unknown")
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {str(e)}")
            return []
    
    def get_system_status(self) -> Dict:
        """Get system status and configuration.
        
        Returns:
            Dictionary with system status
        """
        try:
            stats = self.vector_store_manager.get_stats()
            
            status = {
                "current_city": self.city,
                "available_cities": self.vector_store_manager.get_available_cities(),
                "vector_store_stats": stats,
                "llm_info": self.llm_manager.get_model_info(),
                "chat_history_length": len(self.chat_manager.get_chat_history()),
                "config": {
                    "chunk_size": Config.CHUNK_SIZE,
                    "chunk_overlap": Config.CHUNK_OVERLAP,
                    "max_history": Config.MAX_HISTORY,
                    "embedding_model": self.embedding_model,
                    "llm_provider": self.llm_provider
                },
                "timestamp": datetime.now().isoformat()
            }
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting system status: {str(e)}")
            return {"error": str(e)}

# Example usage and testing
if __name__ == "__main__":
    # Test the RAG chatbot
    try:
        # Initialize chatbot
        chatbot = RAGCityChatbot(city="Paris")
        
        # Get system status
        status = chatbot.get_system_status()
        print(f"System status: {status}")
        
        # Test chat
        test_queries = [
            "What are the best restaurants in Paris?",
            "Tell me about tourist attractions",
            "What's the weather like?",
            "How do I get around the city?"
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            response = chatbot.chat(query)
            print(f"Response: {response[:200]}...")
        
        # Test city switching
        print(f"\nSwitching to Tokyo...")
        success = chatbot.switch_city("Tokyo")
        print(f"Switch successful: {success}")
        
        # Test with new city
        response = chatbot.chat("What are the best places to visit in Tokyo?")
        print(f"Tokyo response: {response[:200]}...")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Make sure to set your API keys in the .env file")

