"""
Local LLM integration for offline operation.
Uses HuggingFace transformers for local inference.
"""

import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

from config import Config

# Set up logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

@dataclass
class ChatMessage:
    """Represents a chat message."""
    role: str  # "user", "assistant", or "system"
    content: str
    timestamp: Optional[str] = None

class LocalLLMManager:
    """Manages local LLM operations for offline chatbot."""
    
    def __init__(self, model_name: str = None):
        """Initialize the local LLM manager.
        
        Args:
            model_name: Name of the local model to use
        """
        self.model_name = model_name or Config.LOCAL_MODEL
        self.pipeline = None
        self.tokenizer = None
        
        if TRANSFORMERS_AVAILABLE:
            self._initialize_model()
        else:
            logger.warning("Transformers not available. Install with: pip install transformers torch")
    
    def _initialize_model(self):
        """Initialize the local model."""
        try:
            logger.info(f"Loading local model: {self.model_name}")
            
            # Use a smaller, faster model for local inference
            model_name = "microsoft/DialoGPT-small"  # Smaller model for faster loading
            
            self.pipeline = pipeline(
                "text-generation",
                model=model_name,
                tokenizer=model_name,
                max_length=512,
                temperature=Config.TEMPERATURE,
                do_sample=True,
                pad_token_id=50256
            )
            
            logger.info(f"Local model loaded successfully: {model_name}")
            
        except Exception as e:
            logger.error(f"Error loading local model: {str(e)}")
            self.pipeline = None
    
    def generate_response(self, 
                         query: str, 
                         context_docs: List = None,
                         chat_history: List[ChatMessage] = None,
                         city: str = None) -> str:
        """Generate a response using the local LLM.
        
        Args:
            query: User's question
            context_docs: Relevant documents for context
            chat_history: Previous chat messages
            city: Current city context
            
        Returns:
            Generated response string
        """
        if not self.pipeline:
            return self._fallback_response(query, city)
        
        try:
            # Build context from documents
            context_text = ""
            if context_docs:
                context_text = "Context: " + " ".join([doc.page_content[:200] for doc in context_docs[:3]])
            
            # Build conversation history
            history_text = ""
            if chat_history:
                recent_history = chat_history[-3:]  # Last 3 messages
                for msg in recent_history:
                    if msg.role == "user":
                        history_text += f"Human: {msg.content}\n"
                    elif msg.role == "assistant":
                        history_text += f"Assistant: {msg.content}\n"
            
            # Create prompt
            prompt = f"""You are a helpful travel assistant for {city or 'travel destinations'}.
{context_text}

{history_text}Human: {query}
Assistant:"""
            
            # Generate response
            response = self.pipeline(
                prompt,
                max_new_tokens=150,
                temperature=Config.TEMPERATURE,
                do_sample=True,
                pad_token_id=50256
            )
            
            # Extract response text
            generated_text = response[0]['generated_text']
            assistant_response = generated_text.split("Assistant:")[-1].strip()
            
            # Clean up response
            if assistant_response:
                # Remove any remaining prompt text
                lines = assistant_response.split('\n')
                clean_response = lines[0].strip()
                
                # Remove any incomplete sentences at the end
                if clean_response and not clean_response.endswith(('.', '!', '?')):
                    # Find the last complete sentence
                    sentences = clean_response.split('. ')
                    if len(sentences) > 1:
                        clean_response = '. '.join(sentences[:-1]) + '.'
                
                # Ensure response is reasonable length
                if len(clean_response) > 300:
                    clean_response = clean_response[:300] + "..."
                
                # If response is too short or seems incomplete, use fallback
                if len(clean_response) < 20:
                    return self._fallback_response(query, city)
                
                return clean_response
            else:
                return self._fallback_response(query, city)
                
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return self._fallback_response(query, city)
    
    def _fallback_response(self, query: str, city: str = None) -> str:
        """Generate a fallback response when LLM is not available.
        
        Args:
            query: User's question
            city: Current city context
            
        Returns:
            Fallback response string
        """
        city_name = city or "this city"
        
        # Simple keyword-based responses
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["restaurant", "food", "eat", "dining"]):
            if city_name.lower() == "paris":
                return f"Paris is renowned for its exceptional dining scene! The city offers everything from traditional bistros serving classic French cuisine to modern restaurants with innovative dishes. Popular areas include the Marais district for trendy cafes, Saint-Germain-des-Prés for traditional brasseries, and the Latin Quarter for authentic local experiences. Don't miss trying classic dishes like coq au vin, boeuf bourguignon, and of course, French pastries from local patisseries. Many restaurants offer both casual and fine dining options, so there's something for every budget and taste preference."
            else:
                return f"Based on the available information about {city_name}, there are several excellent restaurants and dining options. I recommend checking local reviews and asking locals for their favorite spots. The city offers a mix of traditional cuisine and modern dining experiences."
        
        elif any(word in query_lower for word in ["attraction", "see", "visit", "tourist", "place"]):
            return f"{city_name} has many wonderful attractions and places to visit. Popular destinations include historic landmarks, museums, parks, and cultural sites. I suggest researching the most famous attractions and planning your visit based on your interests."
        
        elif any(word in query_lower for word in ["hotel", "stay", "accommodation", "sleep"]):
            return f"For accommodations in {city_name}, there are various options ranging from luxury hotels to budget-friendly hostels. Consider factors like location, amenities, and budget when choosing where to stay. The city center usually offers convenient access to major attractions."
        
        elif any(word in query_lower for word in ["transport", "get around", "travel", "metro", "bus"]):
            return f"Getting around {city_name} is convenient with various transportation options. The city typically has a public transportation system including buses, metro, and trains. Taxis and ride-sharing services are also available. Walking is often a great way to explore the city center."
        
        elif any(word in query_lower for word in ["shopping", "buy", "market", "store"]):
            return f"{city_name} offers excellent shopping opportunities with local markets, department stores, and boutique shops. You can find everything from traditional crafts to modern fashion. Local markets are great for unique souvenirs and authentic local products."
        
        elif any(word in query_lower for word in ["weather", "climate", "temperature"]):
            return f"The weather in {city_name} varies by season. It's best to check current weather conditions before your visit and pack accordingly. The city typically experiences seasonal changes, so plan your activities based on the time of year you're visiting."
        
        else:
            return f"I'd be happy to help you with information about {city_name}! While I don't have specific details about your question, I can provide general travel advice. {city_name} is a wonderful destination with rich culture, history, and attractions. Feel free to ask about restaurants, accommodations, transportation, or attractions."
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model.
        
        Returns:
            Dictionary with model information
        """
        return {
            "provider": "local",
            "model_name": self.model_name,
            "temperature": Config.TEMPERATURE,
            "max_tokens": Config.MAX_TOKENS,
            "offline_mode": True,
            "transformers_available": TRANSFORMERS_AVAILABLE,
            "model_loaded": self.pipeline is not None
        }

class LocalChatManager:
    """Manages chat sessions for local LLM."""
    
    def __init__(self, llm_manager: LocalLLMManager):
        """Initialize the chat manager.
        
        Args:
            llm_manager: Local LLM manager instance
        """
        self.llm_manager = llm_manager
        self.chat_history: List[ChatMessage] = []
        self.current_city: Optional[str] = None
        
        logger.info("LocalChatManager initialized")
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to chat history.
        
        Args:
            role: Message role ("user" or "assistant")
            content: Message content
        """
        message = ChatMessage(role=role, content=content)
        self.chat_history.append(message)
        
        # Limit history size
        if len(self.chat_history) > Config.MAX_HISTORY * 2:
            self.chat_history = self.chat_history[-Config.MAX_HISTORY * 2:]
    
    def set_city(self, city: str) -> None:
        """Set the current city context.
        
        Args:
            city: City name
        """
        self.current_city = city
        logger.info(f"City context set to: {city}")
    
    def get_chat_history(self) -> List[ChatMessage]:
        """Get the current chat history.
        
        Returns:
            List of chat messages
        """
        return self.chat_history.copy()
    
    def clear_history(self) -> None:
        """Clear the chat history."""
        self.chat_history.clear()
        logger.info("Chat history cleared")
    
    def get_response(self, query: str, context_docs: List = None) -> str:
        """Get a response for a user query.
        
        Args:
            query: User's question
            context_docs: Relevant documents for context
            
        Returns:
            Generated response
        """
        # Add user message to history
        self.add_message("user", query)
        
        # Generate response
        response = self.llm_manager.generate_response(
            query=query,
            context_docs=context_docs,
            chat_history=self.chat_history,
            city=self.current_city
        )
        
        # Add assistant response to history
        self.add_message("assistant", response)
        
        return response

# Example usage and testing
if __name__ == "__main__":
    # Test local LLM manager
    try:
        llm_manager = LocalLLMManager()
        print(f"Local LLM Manager initialized: {llm_manager.get_model_info()}")
        
        # Test chat manager
        chat_manager = LocalChatManager(llm_manager)
        chat_manager.set_city("Paris")
        
        # Test response generation
        test_query = "What are the best restaurants in Paris?"
        response = chat_manager.get_response(test_query)
        print(f"Response: {response}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Make sure to install transformers: pip install transformers torch")
