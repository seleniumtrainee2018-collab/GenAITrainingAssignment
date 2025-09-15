"""
Configuration settings for the RAG City Chatbot application.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the RAG chatbot."""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Default Settings
    DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Paris")
    
    # Vector Store Settings
    VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "./vector_store")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))
    
    # LLM Settings
    DEFAULT_MODEL = "gpt-3.5-turbo"
    LOCAL_MODEL = "microsoft/DialoGPT-medium"  # Local model for offline use
    TEMPERATURE = 0.7
    MAX_TOKENS = 1000
    
    # Offline Mode Settings
    OFFLINE_MODE = os.getenv("OFFLINE_MODE", "True").lower() == "true"  # Default to offline mode
    
    # File Paths
    DATA_DIR = "./data"
    PDF_EXTENSIONS = [".pdf"]
    
    # Chat Settings
    MAX_HISTORY = 10
    SYSTEM_PROMPT = """You are a helpful travel assistant specializing in city information and travel destinations. 
    You have access to detailed information about various cities through a knowledge base.
    
    Guidelines:
    - Provide accurate, helpful information about cities, attractions, restaurants, hotels, and travel tips
    - Be conversational and friendly
    - If you don't know something specific, say so rather than making up information
    - Focus on practical, actionable advice for travelers
    - Include relevant details like addresses, hours, prices when available
    
    Always be helpful and informative while maintaining a warm, travel-enthusiast tone."""
    
    # Supported Cities (can be expanded)
    SUPPORTED_CITIES = [
        "Paris", "Tokyo", "New York", "London", "Rome", "Barcelona", 
        "Amsterdam", "Berlin", "Prague", "Vienna", "Florence", "Venice",
        "Madrid", "Lisbon", "Dublin", "Edinburgh", "Stockholm", "Copenhagen"
    ]
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present."""
        if not cls.OFFLINE_MODE:
            if not cls.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is required. Please set it in your .env file or enable OFFLINE_MODE.")
        
        # Create necessary directories
        os.makedirs(cls.DATA_DIR, exist_ok=True)
        os.makedirs(cls.VECTOR_STORE_PATH, exist_ok=True)
        
        return True
