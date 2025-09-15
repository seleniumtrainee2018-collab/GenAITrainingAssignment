# RAG-Based City Chatbot - Complete Project Prompt

## Project Overview
Create a comprehensive RAG (Retrieval-Augmented Generation) chatbot application that provides information and answers questions about different aspects of cities and travel destinations. The application should be ready to use and deploy locally.

## Core Requirements

### 1. **Loaders** ✅
- PDF document loader using PyPDF2/PyPDFLoader
- Web URL loader for scraping city information
- Support for multiple document formats
- Automatic document processing and metadata extraction

### 2. **Splitters** ✅
- Recursive character text splitter
- Configurable chunk size and overlap
- Intelligent text segmentation for optimal retrieval
- Preservation of document structure and context

### 3. **Vector Store** ✅
- ChromaDB for storing document embeddings
- Persistent storage for scalability
- Efficient similarity search capabilities
- Support for multiple embedding models (OpenAI, HuggingFace)

### 4. **LLM Integration** ✅
- OpenAI GPT models integration
- Anthropic Claude models support
- Configurable model parameters
- Streaming response support
- Error handling and fallback mechanisms

### 5. **Chatbot Model & Prompt** ✅
- Specialized travel assistant prompt engineering
- Context-aware response generation
- Conversation history management
- City-specific information retrieval
- Professional and helpful tone

### 6. **Console Interface** ✅
- Rich command-line interface
- Interactive chat functionality
- City switching capabilities
- System status monitoring
- Web source integration
- User-friendly console commands

### 7. **Dynamic City Input** ✅
- Command-line interface with city selection
- Runtime city switching
- Support for multiple cities simultaneously
- Automatic data loading for new cities

### 8. **Web Sites/URLs** ✅
- Web scraping capabilities
- URL-based information extraction
- Integration with document processing pipeline
- Support for multiple web sources per city

## Technical Implementation

### Project Structure
```
rag_city_chatbot/
├── main.py                 # Main CLI application
├── gradio_app.py          # Gradio web interface
├── rag_chatbot.py         # Core RAG chatbot implementation
├── document_processor.py  # PDF loading and text splitting
├── vector_store.py        # ChromaDB vector store management
├── llm_integration.py     # LLM integration and chat
├── config.py              # Configuration settings
├── setup.py               # Setup and installation script
├── create_sample_pdf.py    # Sample PDF creation utility
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment variables template
├── README.md              # Project documentation
├── data/                  # Directory for PDF documents
├── vector_store/          # ChromaDB vector store
└── PROJECT_PROMPT.md      # This file
```

### Key Features Implemented

1. **Document Processing Pipeline**
   - Automatic PDF loading and text extraction
   - Intelligent text chunking with configurable parameters
   - Metadata preservation and city tagging
   - Support for web-based document sources

2. **Vector Store Management**
   - ChromaDB integration with persistent storage
   - Efficient similarity search with scoring
   - City-specific document organization
   - Embedding model flexibility (OpenAI/HuggingFace)

3. **LLM Integration**
   - Multi-provider support (OpenAI, Anthropic)
   - Streaming response capabilities
   - Context-aware prompt engineering
   - Conversation history management

4. **User Interface**
   - Rich command-line interface with interactive chat
   - Real-time chat with city switching
   - System monitoring and status display
   - Console commands for easy navigation

5. **Dynamic City Support**
   - Runtime city switching
   - Automatic data loading for new cities
   - Support for multiple cities simultaneously
   - Web source integration per city

## Usage Examples

### Command Line Interface
```bash
# Basic usage
python main.py --city Paris

# With specific LLM provider
python main.py --city Tokyo --llm-provider anthropic

# Single query mode
python main.py --city "New York" --query "What are the best restaurants?"

# Interactive mode
python main.py --city Paris --interactive

# Interactive console
python main.py --city Paris --interactive
```

### Interactive Console
```bash
python main.py --city Paris --interactive
```

### Setup and Installation
```bash
python setup.py
```

## Configuration

### Environment Variables (.env)
```env
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
DEFAULT_CITY=Paris
VECTOR_STORE_PATH=./vector_store
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### Supported Cities
- Paris, Tokyo, New York, London, Rome
- Barcelona, Amsterdam, Berlin, Prague, Vienna
- Florence, Venice, Madrid, Lisbon, Dublin
- Edinburgh, Stockholm, Copenhagen

## Advanced Features

1. **Web Source Integration**
   - Add URLs for city information
   - Automatic web scraping and processing
   - Integration with existing document pipeline

2. **Multi-Modal Support**
   - Text-based document processing
   - Metadata extraction and organization
   - Source tracking and citation

3. **Scalability Features**
   - Persistent vector storage
   - Efficient similarity search
   - Configurable embedding models
   - Memory-efficient document processing

4. **Error Handling**
   - Graceful API failure handling
   - Fallback mechanisms
   - Comprehensive logging
   - User-friendly error messages

## Testing and Validation

The project includes:
- Sample data creation utilities
- Basic functionality tests
- Import validation
- Configuration verification
- End-to-end testing capabilities

## Deployment Ready

The application is ready for:
- Local development and testing
- Production deployment
- Docker containerization
- Cloud platform deployment
- API integration

## Success Criteria Met

✅ **Loaders**: PDF and web document loading implemented
✅ **Splitters**: Intelligent text chunking with configurable parameters
✅ **Vector Store**: ChromaDB integration with persistent storage
✅ **LLM Integration**: Multi-provider support with streaming
✅ **Chatbot Model**: Specialized travel assistant with prompt engineering
✅ **Console Interface**: Rich command-line interface with full functionality
✅ **Dynamic City Input**: Runtime city switching and management
✅ **Web Sites/URLs**: Web scraping and source integration

This project provides a complete, production-ready RAG-based city chatbot that can be immediately deployed and used for travel information and city guidance.
