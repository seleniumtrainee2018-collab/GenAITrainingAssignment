"""
Setup script for the RAG City Chatbot application.
Handles initial setup, environment configuration, and testing.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python version: {sys.version}")
    return True

def install_requirements():
    """Install required packages."""
    print("📦 Installing required packages...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = [
        "data",
        "vector_store",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def setup_environment():
    """Set up environment file."""
    print("🔧 Setting up environment...")
    
    env_file = Path(".env")
    env_example = Path("env_example.txt")
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file and add your API keys")
    elif env_file.exists():
        print("✅ .env file already exists")
    else:
        print("❌ env_example.txt not found")
        return False
    
    return True

def create_sample_data():
    """Create sample data for testing."""
    print("📄 Creating sample data...")
    
    # Check if sample PDF exists
    sample_pdf = Path("data/paris_travel_guide.pdf")
    sample_txt = Path("data/paris_travel_guide.txt")
    
    if sample_txt.exists() and not sample_pdf.exists():
        print("📝 Converting text file to PDF...")
        try:
            # Try to create PDF using reportlab
            from create_sample_pdf import create_sample_pdf
            if create_sample_pdf():
                print("✅ Sample PDF created")
            else:
                print("⚠️  Could not create PDF, but text file is available")
        except ImportError:
            print("⚠️  reportlab not available, using text file instead")
    elif sample_pdf.exists():
        print("✅ Sample PDF already exists")
    elif sample_txt.exists():
        print("✅ Sample text file exists")
    else:
        print("❌ No sample data found")
        return False
    
    return True

def test_imports():
    """Test if all required modules can be imported."""
    print("🧪 Testing imports...")
    
    required_modules = [
        "langchain",
        "chromadb",
        "gradio",
        "openai",
        "anthropic"
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"❌ Failed to import: {', '.join(failed_imports)}")
        return False
    
    print("✅ All imports successful")
    return True

def run_basic_test():
    """Run a basic test of the application."""
    print("🚀 Running basic test...")
    
    try:
        # Test configuration
        from config import Config
        print("✅ Configuration loaded")
        
        # Test document processor
        from document_processor import DocumentProcessor
        processor = DocumentProcessor()
        print("✅ Document processor initialized")
        
        # Test vector store (without API key)
        from vector_store import VectorStoreManager
        vs_manager = VectorStoreManager(embedding_model="huggingface")
        print("✅ Vector store initialized")
        
        print("✅ Basic test passed")
        return True
        
    except Exception as e:
        print(f"❌ Basic test failed: {e}")
        return False

def main():
    """Main setup function."""
    print("🌍 RAG City Chatbot Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Install requirements
    if not install_requirements():
        return False
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Create sample data
    if not create_sample_data():
        return False
    
    # Test imports
    if not test_imports():
        return False
    
    # Run basic test
    if not run_basic_test():
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file and add your API keys")
    print("2. Run: python main.py --city Paris")
    print("3. Or run: python gradio_app.py for web interface")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

