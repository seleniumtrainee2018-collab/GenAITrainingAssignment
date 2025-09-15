"""
LLM integration module for OpenAI and Anthropic models.
Handles chat completion and response generation.
"""

import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

from langchain_community.llms import OpenAI
from langchain_community.chat_models import ChatOpenAI
from langchain.schema import Document, HumanMessage, SystemMessage, AIMessage
from langchain.callbacks import StreamingStdOutCallbackHandler
from langchain_community.llms import Anthropic

from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ChatMessage:
    """Represents a chat message."""
    role: str  # "user", "assistant", or "system"
    content: str
    timestamp: Optional[str] = None

class LLMManager:
    """Manages LLM operations for the chatbot."""
    
    def __init__(self, model_name: str = None, provider: str = "openai"):
        """Initialize the LLM manager.
        
        Args:
            model_name: Name of the model to use
            provider: LLM provider ("openai" or "anthropic")
        """
        self.provider = provider.lower()
        self.model_name = model_name or self._get_default_model()
        self.llm = self._initialize_llm()
        
        logger.info(f"LLMManager initialized with provider={self.provider}, model={self.model_name}")
    
    def _get_default_model(self) -> str:
        """Get the default model based on provider."""
        if self.provider == "openai":
            return Config.DEFAULT_MODEL
        elif self.provider == "anthropic":
            return "claude-3-sonnet-20240229"
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _initialize_llm(self):
        """Initialize the LLM based on provider."""
        if Config.OFFLINE_MODE:
            # Use local LLM for offline mode
            from local_llm import LocalLLMManager
            return LocalLLMManager(self.model_name)
        
        elif self.provider == "openai":
            if not Config.OPENAI_API_KEY:
                raise ValueError("OpenAI API key is required")
            
            return ChatOpenAI(
                model_name=self.model_name,
                openai_api_key=Config.OPENAI_API_KEY,
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_TOKENS,
                streaming=True,
                callbacks=[StreamingStdOutCallbackHandler()]
            )
        
        elif self.provider == "anthropic":
            if not Config.ANTHROPIC_API_KEY:
                raise ValueError("Anthropic API key is required")
            
            return Anthropic(
                model=self.model_name,
                anthropic_api_key=Config.ANTHROPIC_API_KEY,
                temperature=Config.TEMPERATURE,
                max_tokens_to_sample=Config.MAX_TOKENS
            )
        
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def generate_response(self, 
                         query: str, 
                         context_docs: List[Document] = None,
                         chat_history: List[ChatMessage] = None,
                         city: str = None) -> str:
        """Generate a response using the LLM.
        
        Args:
            query: User's question
            context_docs: Relevant documents for context
            chat_history: Previous chat messages
            city: Current city context
            
        Returns:
            Generated response string
        """
        try:
            # Check if using local LLM
            if Config.OFFLINE_MODE:
                return self.llm.generate_response(query, context_docs, chat_history, city)
            
            # Prepare the prompt
            prompt = self._build_prompt(query, context_docs, city)
            
            # Prepare messages for chat
            messages = self._prepare_messages(prompt, chat_history)
            
            # Generate response
            if self.provider == "openai":
                response = self.llm(messages)
                return response.content if hasattr(response, 'content') else str(response)
            
            elif self.provider == "anthropic":
                # Convert messages to Anthropic format
                anthropic_messages = self._convert_to_anthropic_format(messages)
                response = self.llm(anthropic_messages)
                return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"I apologize, but I encountered an error while processing your request: {str(e)}"
    
    def _build_prompt(self, query: str, context_docs: List[Document] = None, city: str = None) -> str:
        """Build the prompt for the LLM.
        
        Args:
            query: User's question
            context_docs: Relevant documents
            city: Current city
            
        Returns:
            Formatted prompt string
        """
        # Base system prompt
        system_prompt = Config.SYSTEM_PROMPT
        
        # Add city context
        if city:
            system_prompt += f"\n\nCurrent city context: {city}"
        
        # Add context from documents
        context_text = ""
        if context_docs:
            context_text = "\n\nRelevant information from the knowledge base:\n"
            for i, doc in enumerate(context_docs, 1):
                context_text += f"\n{i}. {doc.page_content}\n"
                if doc.metadata.get("source"):
                    context_text += f"   Source: {doc.metadata['source']}\n"
        
        # Combine everything
        full_prompt = f"{system_prompt}{context_text}\n\nUser question: {query}\n\nPlease provide a helpful and informative response based on the available information."
        
        return full_prompt
    
    def _prepare_messages(self, prompt: str, chat_history: List[ChatMessage] = None) -> List:
        """Prepare messages for the LLM.
        
        Args:
            prompt: Full prompt string
            chat_history: Previous chat messages
            
        Returns:
            List of message objects
        """
        messages = []
        
        # Add system message
        messages.append(SystemMessage(content=Config.SYSTEM_PROMPT))
        
        # Add chat history (limited to avoid token limits)
        if chat_history:
            recent_history = chat_history[-Config.MAX_HISTORY:] if len(chat_history) > Config.MAX_HISTORY else chat_history
            
            for msg in recent_history:
                if msg.role == "user":
                    messages.append(HumanMessage(content=msg.content))
                elif msg.role == "assistant":
                    messages.append(AIMessage(content=msg.content))
        
        # Add current query
        messages.append(HumanMessage(content=prompt))
        
        return messages
    
    def _convert_to_anthropic_format(self, messages: List) -> str:
        """Convert LangChain messages to Anthropic format.
        
        Args:
            messages: List of LangChain message objects
            
        Returns:
            Anthropic-formatted string
        """
        anthropic_text = ""
        
        for msg in messages:
            if isinstance(msg, SystemMessage):
                anthropic_text += f"System: {msg.content}\n\n"
            elif isinstance(msg, HumanMessage):
                anthropic_text += f"Human: {msg.content}\n\n"
            elif isinstance(msg, AIMessage):
                anthropic_text += f"Assistant: {msg.content}\n\n"
        
        anthropic_text += "Assistant:"
        return anthropic_text
    
    def stream_response(self, 
                       query: str, 
                       context_docs: List[Document] = None,
                       chat_history: List[ChatMessage] = None,
                       city: str = None):
        """Stream response from the LLM.
        
        Args:
            query: User's question
            context_docs: Relevant documents for context
            chat_history: Previous chat messages
            city: Current city context
            
        Yields:
            Response chunks as they are generated
        """
        try:
            # Prepare the prompt
            prompt = self._build_prompt(query, context_docs, city)
            
            # Prepare messages for chat
            messages = self._prepare_messages(prompt, chat_history)
            
            # Stream response
            if self.provider == "openai":
                for chunk in self.llm.stream(messages):
                    if hasattr(chunk, 'content'):
                        yield chunk.content
                    else:
                        yield str(chunk)
            
            elif self.provider == "anthropic":
                # Anthropic doesn't support streaming in this implementation
                response = self.generate_response(query, context_docs, chat_history, city)
                yield response
            
        except Exception as e:
            logger.error(f"Error streaming response: {str(e)}")
            yield f"I apologize, but I encountered an error: {str(e)}"
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model.
        
        Returns:
            Dictionary with model information
        """
        if Config.OFFLINE_MODE:
            return self.llm.get_model_info()
        
        return {
            "provider": self.provider,
            "model_name": self.model_name,
            "temperature": Config.TEMPERATURE,
            "max_tokens": Config.MAX_TOKENS,
            "api_key_configured": bool(
                Config.OPENAI_API_KEY if self.provider == "openai" 
                else Config.ANTHROPIC_API_KEY
            )
        }

class ChatManager:
    """Manages chat sessions and conversation history."""
    
    def __init__(self, llm_manager: LLMManager):
        """Initialize the chat manager.
        
        Args:
            llm_manager: LLM manager instance
        """
        self.llm_manager = llm_manager
        self.chat_history: List[ChatMessage] = []
        self.current_city: Optional[str] = None
        
        logger.info("ChatManager initialized")
    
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
    
    def get_response(self, query: str, context_docs: List[Document] = None) -> str:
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
    # Test LLM manager
    try:
        llm_manager = LLMManager(provider="openai")
        print(f"LLM Manager initialized: {llm_manager.get_model_info()}")
        
        # Test chat manager
        chat_manager = ChatManager(llm_manager)
        chat_manager.set_city("Paris")
        
        # Test response generation
        test_query = "What are the best restaurants in Paris?"
        response = chat_manager.get_response(test_query)
        print(f"Response: {response}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Make sure to set your API keys in the .env file")
