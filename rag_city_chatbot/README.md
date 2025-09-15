# RAG-Based City Chatbot

A Retrieval-Augmented Generation (RAG) chatbot application that provides information and answers questions about different aspects of cities and travel destinations.

## Features

- **PDF Document Processing**: Load and process city information from PDF documents
- **Text Splitting**: Intelligent chunking of documents for better retrieval
- **Vector Storage**: ChromaDB for storing document embeddings
- **LLM Integration**: OpenAI GPT models for generating responses
- **Interactive Console**: Rich command-line interface
- **Dynamic City Selection**: Choose different cities dynamically
- **Web Scraping**: Optional URL-based information extraction

## Installation

### 🚀 **Super Easy Way (For Beginners)**

**Just double-click these files:**

1. **`INSTALL_AND_RUN.bat`** - Automatically installs everything and starts the chatbot
2. **`START_HERE.bat`** - Easy menu to choose what you want to do

**That's it! No technical knowledge needed!**

### 📋 **Manual Installation (For Advanced Users)**

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables (optional for offline mode):
   - Copy `env_example.txt` to `.env`
   - For online mode: Add your OpenAI API key to the `.env` file
   - For offline mode: No API keys needed!

## Usage

### Offline Mode (No API Keys Required)
```bash
# Basic offline usage
python main.py --city Paris --embedding-model huggingface

# Interactive chat (offline)
python main.py --city Paris --interactive --embedding-model huggingface

# Single query (offline)
python main.py --city "Tokyo" --query "What are the best restaurants?" --embedding-model huggingface
```

### Online Mode (Requires API Keys)
```bash
# With OpenAI (requires API key)
python main.py --city Paris

# With Anthropic (requires API key)
python main.py --city "New York" --llm-provider anthropic
```

## Project Structure

```
rag_city_chatbot/
├── main.py                 # Main application entry point
├── rag_chatbot.py         # Core RAG chatbot implementation
├── document_processor.py  # PDF loading and text splitting
├── vector_store.py        # Vector store management
├── llm_integration.py     # LLM integration and chat
├── config.py              # Configuration settings
├── setup.py               # Setup and installation script
├── create_sample_pdf.py    # Sample PDF creation utility
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment variables template
├── data/                  # Directory for PDF documents
├── vector_store/          # ChromaDB vector store
└── README.md              # This file
```

## Configuration

Edit `config.py` to customize:
- Chunk size and overlap
- Vector store settings
- LLM parameters
- Default city

## Adding New Cities

1. Place PDF documents in the `data/` directory
2. Run the document processor to create embeddings
3. The chatbot will automatically detect and use the new city data

## API Keys (Optional)

The application can run in **offline mode** without any API keys:

- **Offline Mode**: Uses HuggingFace embeddings and local models (no API keys needed)
- **Online Mode**: Requires OpenAI API Key (for GPT models) or Anthropic API Key (for Claude models)

### Offline Mode Setup
```bash
# Install offline dependencies
pip install transformers torch

# Run in offline mode (default)
python main.py --city Paris --embedding-model huggingface
```

## Console Commands

When in interactive mode, you can use these commands:

- `quit`, `exit`, or `q` - Exit the application
- `switch <city>` - Switch to a different city
- `status` - Show system status
- `clear` - Clear chat history
- `add web <urls>` - Add web sources (space or comma separated)
- `help` - Show help message

## Example Questions

- "What are the best restaurants in this city?"
- "Tell me about tourist attractions"
- "What's the best way to get around?"
- "Where should I stay?"
- "What are the must-see places?"
- "Tell me about local culture and customs"

## License

MIT License
