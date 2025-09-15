"""
Document processing module for loading PDFs and splitting text.
Handles PDF loading, text extraction, and intelligent chunking.
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_community.document_loaders import WebBaseLoader
from langchain.text_splitter import CharacterTextSplitter

from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles document loading and text splitting for the RAG system."""
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """Initialize the document processor.
        
        Args:
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        logger.info(f"DocumentProcessor initialized with chunk_size={self.chunk_size}, chunk_overlap={self.chunk_overlap}")
    
    def load_pdf_documents(self, city: str) -> List[Document]:
        """Load PDF documents for a specific city.
        
        Args:
            city: Name of the city to load documents for
            
        Returns:
            List of Document objects
        """
        documents = []
        data_dir = Path(Config.DATA_DIR)
        
        # Look for PDF files in the data directory
        pdf_files = list(data_dir.glob(f"*{city.lower()}*.pdf")) + list(data_dir.glob(f"*{city}*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found for city: {city}")
            # Create a sample document if none exists
            return self._create_sample_document(city)
        
        for pdf_file in pdf_files:
            try:
                logger.info(f"Loading PDF: {pdf_file}")
                loader = PyPDFLoader(str(pdf_file))
                docs = loader.load()
                
                # Add metadata
                for doc in docs:
                    doc.metadata.update({
                        "source": str(pdf_file),
                        "city": city,
                        "file_type": "pdf"
                    })
                
                documents.extend(docs)
                logger.info(f"Successfully loaded {len(docs)} pages from {pdf_file}")
                
            except Exception as e:
                logger.error(f"Error loading PDF {pdf_file}: {str(e)}")
                continue
        
        return documents
    
    def load_web_documents(self, urls: List[str], city: str) -> List[Document]:
        """Load documents from web URLs.
        
        Args:
            urls: List of URLs to load
            city: City name for metadata
            
        Returns:
            List of Document objects
        """
        documents = []
        
        for url in urls:
            try:
                logger.info(f"Loading web document: {url}")
                loader = WebBaseLoader(url)
                docs = loader.load()
                
                # Add metadata
                for doc in docs:
                    doc.metadata.update({
                        "source": url,
                        "city": city,
                        "file_type": "web"
                    })
                
                documents.extend(docs)
                logger.info(f"Successfully loaded web document from {url}")
                
            except Exception as e:
                logger.error(f"Error loading web document {url}: {str(e)}")
                continue
        
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into smaller chunks.
        
        Args:
            documents: List of Document objects to split
            
        Returns:
            List of split Document objects
        """
        if not documents:
            logger.warning("No documents to split")
            return []
        
        logger.info(f"Splitting {len(documents)} documents into chunks")
        split_docs = self.text_splitter.split_documents(documents)
        
        logger.info(f"Created {len(split_docs)} chunks from {len(documents)} documents")
        return split_docs
    
    def process_city_documents(self, city: str, urls: Optional[List[str]] = None) -> List[Document]:
        """Process all documents for a city (PDFs and web sources).
        
        Args:
            city: Name of the city
            urls: Optional list of URLs to include
            
        Returns:
            List of processed Document objects
        """
        all_documents = []
        
        # Load PDF documents
        pdf_docs = self.load_pdf_documents(city)
        all_documents.extend(pdf_docs)
        
        # Load web documents if URLs provided
        if urls:
            web_docs = self.load_web_documents(urls, city)
            all_documents.extend(web_docs)
        
        # Split documents into chunks
        split_docs = self.split_documents(all_documents)
        
        logger.info(f"Processed {len(split_docs)} document chunks for city: {city}")
        return split_docs
    
    def _create_sample_document(self, city: str) -> List[Document]:
        """Create a sample document for testing purposes.
        
        Args:
            city: Name of the city
            
        Returns:
            List containing one sample Document
        """
        sample_content = f"""
        Welcome to {city} - A Travel Guide
        
        {city} is a magnificent city with rich history and culture. Here are some key highlights:
        
        Attractions:
        - Historic landmarks and monuments
        - Museums and art galleries
        - Beautiful parks and gardens
        - Architectural marvels
        
        Food & Dining:
        - Traditional local cuisine
        - Fine dining restaurants
        - Street food markets
        - Cafes and bistros
        
        Transportation:
        - Public transportation system
        - Taxi and ride-sharing services
        - Walking tours
        - Bike rentals
        
        Accommodation:
        - Luxury hotels
        - Budget-friendly hostels
        - Boutique accommodations
        - Vacation rentals
        
        Shopping:
        - Local markets
        - Shopping districts
        - Souvenir shops
        - Designer boutiques
        
        Nightlife:
        - Bars and pubs
        - Nightclubs
        - Live music venues
        - Cultural performances
        
        This is a sample document. For real information about {city}, please add actual PDF documents to the data folder.
        """
        
        sample_doc = Document(
            page_content=sample_content,
            metadata={
                "source": f"sample_{city.lower()}.txt",
                "city": city,
                "file_type": "sample"
            }
        )
        
        logger.info(f"Created sample document for {city}")
        return [sample_doc]
    
    def get_available_cities(self) -> List[str]:
        """Get list of cities with available documents.
        
        Returns:
            List of city names
        """
        data_dir = Path(Config.DATA_DIR)
        cities = set()
        
        # Check for PDF files
        for pdf_file in data_dir.glob("*.pdf"):
            filename = pdf_file.stem.lower()
            for city in Config.SUPPORTED_CITIES:
                if city.lower() in filename:
                    cities.add(city)
        
        # If no PDFs found, return supported cities
        if not cities:
            cities = set(Config.SUPPORTED_CITIES)
        
        return sorted(list(cities))

# Example usage and testing
if __name__ == "__main__":
    processor = DocumentProcessor()
    
    # Test with a sample city
    test_city = "Paris"
    documents = processor.process_city_documents(test_city)
    
    print(f"Processed {len(documents)} documents for {test_city}")
    if documents:
        print(f"First document preview: {documents[0].page_content[:200]}...")
        print(f"Metadata: {documents[0].metadata}")
