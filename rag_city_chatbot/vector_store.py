"""
Vector store management module using ChromaDB.
Handles embedding storage, retrieval, and similarity search.
"""

import os
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path

import chromadb
from chromadb.config import Settings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OpenAIEmbeddings
from langchain.schema import Document
from langchain_community.embeddings import HuggingFaceEmbeddings

from config import Config

# Set up logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

class VectorStoreManager:
    """Manages vector store operations using ChromaDB."""
    
    def __init__(self, persist_directory: str = None, embedding_model: str = "openai"):
        """Initialize the vector store manager.
        
        Args:
            persist_directory: Directory to persist the vector store
            embedding_model: Embedding model to use ("openai" or "huggingface")
        """
        self.persist_directory = persist_directory or Config.VECTOR_STORE_PATH
        self.embedding_model = embedding_model
        
        # Initialize embeddings
        self.embeddings = self._initialize_embeddings()
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize vector store
        self.vector_store = None
        self._initialize_vector_store()
        
        logger.info(f"VectorStoreManager initialized with persist_directory={self.persist_directory}")
    
    def _initialize_embeddings(self):
        """Initialize the embedding model."""
        if self.embedding_model == "openai" and not Config.OFFLINE_MODE:
            if not Config.OPENAI_API_KEY:
                logger.warning("OpenAI API key not found, falling back to HuggingFace embeddings")
                return HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    model_kwargs={'device': 'cpu'}
                )
            return OpenAIEmbeddings(openai_api_key=Config.OPENAI_API_KEY)
        
        # Default to HuggingFace embeddings for offline mode or when specified
        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
    
    def _initialize_vector_store(self):
        """Initialize the Chroma vector store."""
        try:
            # Try to load existing vector store
            self.vector_store = Chroma(
                client=self.client,
                collection_name="city_documents",
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
            logger.info("Loaded existing vector store")
        except Exception as e:
            logger.info(f"Creating new vector store: {str(e)}")
            self.vector_store = Chroma(
                client=self.client,
                collection_name="city_documents",
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
    
    def add_documents(self, documents: List[Document], city: str) -> bool:
        """Add documents to the vector store.
        
        Args:
            documents: List of Document objects to add
            city: City name for organization
            
        Returns:
            True if successful, False otherwise
        """
        if not documents:
            logger.warning("No documents to add")
            return False
        
        try:
            # Add metadata for city organization
            for doc in documents:
                doc.metadata["city"] = city
            
            # Add documents to vector store
            self.vector_store.add_documents(documents)
            
            # Persist the changes
            self.vector_store.persist()
            
            logger.info(f"Successfully added {len(documents)} documents for city: {city}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            return False
    
    def search_documents(self, query: str, city: str = None, k: int = 5) -> List[Document]:
        """Search for relevant documents.
        
        Args:
            query: Search query
            city: Optional city filter
            k: Number of documents to return
            
        Returns:
            List of relevant Document objects
        """
        try:
            # Prepare search filter
            filter_dict = {}
            if city:
                filter_dict["city"] = city
            
            # Perform similarity search
            if filter_dict:
                docs = self.vector_store.similarity_search(
                    query, 
                    k=k, 
                    filter=filter_dict
                )
            else:
                docs = self.vector_store.similarity_search(query, k=k)
            
            logger.info(f"Found {len(docs)} relevant documents for query: {query}")
            return docs
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def search_with_scores(self, query: str, city: str = None, k: int = 5) -> List[Tuple[Document, float]]:
        """Search for relevant documents with similarity scores.
        
        Args:
            query: Search query
            city: Optional city filter
            k: Number of documents to return
            
        Returns:
            List of tuples (Document, score)
        """
        try:
            # Prepare search filter
            filter_dict = {}
            if city:
                filter_dict["city"] = city
            
            # Perform similarity search with scores
            if filter_dict:
                results = self.vector_store.similarity_search_with_score(
                    query, 
                    k=k, 
                    filter=filter_dict
                )
            else:
                results = self.vector_store.similarity_search_with_score(query, k=k)
            
            logger.info(f"Found {len(results)} relevant documents with scores for query: {query}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching documents with scores: {str(e)}")
            return []
    
    def get_city_documents(self, city: str) -> List[Document]:
        """Get all documents for a specific city.
        
        Args:
            city: City name
            
        Returns:
            List of Document objects for the city
        """
        try:
            # Get all documents for the city
            collection = self.client.get_collection("city_documents")
            results = collection.get(
                where={"city": city},
                include=["documents", "metadatas"]
            )
            
            documents = []
            for i, doc_content in enumerate(results["documents"]):
                doc = Document(
                    page_content=doc_content,
                    metadata=results["metadatas"][i] if results["metadatas"] else {}
                )
                documents.append(doc)
            
            logger.info(f"Retrieved {len(documents)} documents for city: {city}")
            return documents
            
        except Exception as e:
            logger.error(f"Error retrieving city documents: {str(e)}")
            return []
    
    def get_available_cities(self) -> List[str]:
        """Get list of cities with documents in the vector store.
        
        Returns:
            List of city names
        """
        try:
            collection = self.client.get_collection("city_documents")
            results = collection.get(
                include=["metadatas"]
            )
            
            cities = set()
            if results["metadatas"]:
                for metadata in results["metadatas"]:
                    if "city" in metadata:
                        cities.add(metadata["city"])
            
            return sorted(list(cities))
            
        except Exception as e:
            logger.error(f"Error retrieving available cities: {str(e)}")
            return []
    
    def delete_city_documents(self, city: str) -> bool:
        """Delete all documents for a specific city.
        
        Args:
            city: City name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            collection = self.client.get_collection("city_documents")
            
            # Get document IDs for the city
            results = collection.get(
                where={"city": city},
                include=["ids"]
            )
            
            if results["ids"]:
                collection.delete(ids=results["ids"])
                logger.info(f"Deleted {len(results['ids'])} documents for city: {city}")
                return True
            else:
                logger.info(f"No documents found for city: {city}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting city documents: {str(e)}")
            return False
    
    def reset_vector_store(self) -> bool:
        """Reset the entire vector store.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Delete the collection
            self.client.delete_collection("city_documents")
            
            # Reinitialize
            self._initialize_vector_store()
            
            logger.info("Vector store reset successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error resetting vector store: {str(e)}")
            return False
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store.
        
        Returns:
            Dictionary with statistics
        """
        try:
            collection = self.client.get_collection("city_documents")
            count = collection.count()
            
            # Get city distribution
            results = collection.get(include=["metadatas"])
            city_counts = {}
            if results["metadatas"]:
                for metadata in results["metadatas"]:
                    city = metadata.get("city", "unknown")
                    city_counts[city] = city_counts.get(city, 0) + 1
            
            stats = {
                "total_documents": count,
                "cities": city_counts,
                "embedding_model": self.embedding_model,
                "persist_directory": self.persist_directory
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting vector store stats: {str(e)}")
            return {"error": str(e)}

# Example usage and testing
if __name__ == "__main__":
    # Test the vector store manager
    vs_manager = VectorStoreManager()
    
    # Get stats
    stats = vs_manager.get_stats()
    print(f"Vector store stats: {stats}")
    
    # Get available cities
    cities = vs_manager.get_available_cities()
    print(f"Available cities: {cities}")
    
    # Test search
    if cities:
        test_query = "restaurants and food"
        results = vs_manager.search_documents(test_query, cities[0], k=3)
        print(f"Search results for '{test_query}': {len(results)} documents")
        if results:
            print(f"First result: {results[0].page_content[:200]}...")