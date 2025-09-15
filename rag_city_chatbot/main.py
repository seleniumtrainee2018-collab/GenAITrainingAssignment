"""
Main application entry point for the RAG City Chatbot.
Supports command-line interface and dynamic city selection.
"""

import argparse
import logging
import sys
import os
from typing import List, Optional

from rag_chatbot import RAGCityChatbot
from config import Config

# Set up logging
logging.basicConfig(
    level=logging.WARNING,  # Reduced verbosity
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CityChatbotCLI:
    """Command-line interface for the RAG city chatbot."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.chatbot = None
        self.current_city = None
        
        logger.info("CityChatbotCLI initialized")
    
    def initialize_chatbot(self, city: str, llm_provider: str = "openai", embedding_model: str = "openai") -> bool:
        """Initialize the chatbot.
        
        Args:
            city: City name
            llm_provider: LLM provider
            embedding_model: Embedding model
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Initializing chatbot for city: {city}")
            
            self.chatbot = RAGCityChatbot(
                city=city,
                llm_provider=llm_provider,
                embedding_model=embedding_model
            )
            
            self.current_city = city
            
            # Get city info
            city_info = self.chatbot.get_city_info(city)
            
            print(f"✅ Chatbot initialized for {city}!")
            print(f"📚 Documents loaded: {city_info.get('document_count', 0)}")
            print(f"🤖 LLM: {city_info.get('llm_info', {}).get('model_name', 'Unknown')}")
            print(f"🔍 Embedding model: {embedding_model}")
            print(f"🏙️ Available cities: {', '.join(city_info.get('available_cities', []))}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error initializing chatbot: {str(e)}")
            logger.error(f"Error initializing chatbot: {str(e)}")
            return False
    
    def interactive_chat(self):
        """Start interactive chat session."""
        if not self.chatbot:
            print("❌ Chatbot not initialized. Please initialize first.")
            return
        
        print(f"\n🌍 Chatting about {self.current_city}")
        print("Type 'quit', 'exit', or 'q' to end the session")
        print("Type 'switch <city>' to switch cities")
        print("Type 'status' to see system status")
        print("Type 'clear' to clear chat history")
        print("Type 'help' for more commands")
        print("-" * 50)
        
        while True:
            try:
                user_input = input(f"\n[{self.current_city}] You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                elif user_input.lower() == 'status':
                    self.show_status()
                    continue
                
                elif user_input.lower() == 'clear':
                    self.chatbot.clear_chat_history()
                    print("✅ Chat history cleared!")
                    continue
                
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                elif user_input.lower().startswith('switch '):
                    new_city = user_input[7:].strip()
                    if self.switch_city(new_city):
                        continue
                
                elif user_input.lower().startswith('add web '):
                    urls_text = user_input[8:].strip()
                    self.add_web_sources(urls_text)
                    continue
                
                # Regular chat
                print(f"\n🤖 Bot: ", end="", flush=True)
                response = self.chatbot.chat(user_input, self.current_city)
                print(response)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                logger.error(f"Error in interactive chat: {str(e)}")
    
    def switch_city(self, new_city: str) -> bool:
        """Switch to a different city.
        
        Args:
            new_city: New city name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            success = self.chatbot.switch_city(new_city)
            if success:
                self.current_city = new_city
                city_info = self.chatbot.get_city_info(new_city)
                
                print(f"✅ Switched to {new_city}!")
                print(f"📚 Documents available: {city_info.get('document_count', 0)}")
                return True
            else:
                print(f"❌ Failed to switch to {new_city}. Please check if data is available.")
                return False
                
        except Exception as e:
            print(f"❌ Error switching city: {str(e)}")
            logger.error(f"Error switching city: {str(e)}")
            return False
    
    def add_web_sources(self, urls_text: str):
        """Add web sources for the current city.
        
        Args:
            urls_text: URLs separated by spaces or commas
        """
        try:
            # Parse URLs
            urls = []
            for separator in [',', ' ', '\n']:
                if separator in urls_text:
                    urls = [url.strip() for url in urls_text.split(separator) if url.strip()]
                    break
            
            if not urls:
                urls = [urls_text.strip()]
            
            success = self.chatbot.add_web_sources(self.current_city, urls)
            
            if success:
                print(f"✅ Successfully added {len(urls)} web sources for {self.current_city}!")
            else:
                print(f"❌ Failed to add web sources for {self.current_city}")
                
        except Exception as e:
            print(f"❌ Error adding web sources: {str(e)}")
            logger.error(f"Error adding web sources: {str(e)}")
    
    def show_status(self):
        """Show system status."""
        try:
            status = self.chatbot.get_system_status()
            
            print("\n🔍 System Status:")
            print(f"Current City: {status.get('current_city', 'Unknown')}")
            print(f"Available Cities: {', '.join(status.get('available_cities', []))}")
            print(f"Total Documents: {status.get('vector_store_stats', {}).get('total_documents', 0)}")
            print(f"Chat History Length: {status.get('chat_history_length', 0)}")
            print(f"LLM Provider: {status.get('llm_info', {}).get('provider', 'Unknown')}")
            print(f"Model: {status.get('llm_info', {}).get('model_name', 'Unknown')}")
            print(f"Embedding Model: {status.get('config', {}).get('embedding_model', 'Unknown')}")
            
        except Exception as e:
            print(f"❌ Error getting status: {str(e)}")
            logger.error(f"Error getting status: {str(e)}")
    
    def show_help(self):
        """Show help information."""
        print("\n📖 Available Commands:")
        print("  quit/exit/q     - Exit the application")
        print("  switch <city>   - Switch to a different city")
        print("  status          - Show system status")
        print("  clear           - Clear chat history")
        print("  add web <urls>  - Add web sources (space or comma separated)")
        print("  help            - Show this help message")
        print("\n💡 Example Questions:")
        print("  What are the best restaurants in this city?")
        print("  Tell me about tourist attractions")
        print("  What's the best way to get around?")
        print("  Where should I stay?")
        print("  What are the must-see places?")
    
    def run_single_query(self, query: str, city: str = None) -> str:
        """Run a single query and return the response.
        
        Args:
            query: User's question
            city: Optional city override
            
        Returns:
            Bot's response
        """
        if not self.chatbot:
            return "❌ Chatbot not initialized"
        
        try:
            response = self.chatbot.chat(query, city or self.current_city)
            return response
            
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            logger.error(f"Error in single query: {str(e)}")
            return error_msg

def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="RAG-based City Chatbot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --city Paris
  python main.py --city Tokyo --llm-provider anthropic
  python main.py --city New York --query "What are the best restaurants?"
  python main.py --city Paris --interactive
        """
    )
    
    parser.add_argument(
        "--city", 
        type=str, 
        default=Config.DEFAULT_CITY,
        help=f"City name (default: {Config.DEFAULT_CITY})"
    )
    
    parser.add_argument(
        "--llm-provider", 
        type=str, 
        choices=["openai", "anthropic"],
        default="openai",
        help="LLM provider (default: openai)"
    )
    
    parser.add_argument(
        "--embedding-model", 
        type=str, 
        choices=["openai", "huggingface"],
        default="openai",
        help="Embedding model (default: openai)"
    )
    
    parser.add_argument(
        "--query", 
        type=str,
        help="Single query to ask the bot"
    )
    
    
    parser.add_argument(
        "--interactive", 
        action="store_true",
        help="Start interactive chat session"
    )
    
    parser.add_argument(
        "--verbose", 
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Validate configuration
        Config.validate_config()
        
        
        # Initialize CLI
        cli = CityChatbotCLI()
        
        # Initialize chatbot
        if not cli.initialize_chatbot(args.city, args.llm_provider, args.embedding_model):
            sys.exit(1)
        
        # Single query mode
        if args.query:
            print(f"\n🌍 Querying about {args.city}")
            print(f"❓ Question: {args.query}")
            print(f"🤖 Answer: {cli.run_single_query(args.query, args.city)}")
            return
        
        # Interactive mode
        if args.interactive:
            cli.interactive_chat()
            return
        
        # Default: start interactive chat
        cli.interactive_chat()
        
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        logger.error(f"Error in main: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
