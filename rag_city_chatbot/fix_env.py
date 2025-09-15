"""
Script to fix the corrupted .env file and set up offline mode.
"""

import os

def fix_env_file():
    """Fix the corrupted .env file."""
    
    # Remove the corrupted .env file
    if os.path.exists('.env'):
        try:
            os.remove('.env')
            print("✅ Removed corrupted .env file")
        except Exception as e:
            print(f"❌ Error removing .env file: {e}")
            return False
    
    # Create new .env file with offline mode
    env_content = """# OpenAI API Key (Optional - only needed for online mode)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (Optional - only needed for online mode)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Default City
DEFAULT_CITY=Paris

# Vector Store Settings
VECTOR_STORE_PATH=./vector_store
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Offline Mode (Set to True to use local models without API keys)
OFFLINE_MODE=True
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created new .env file with offline mode enabled")
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Fixing .env file for offline mode...")
    if fix_env_file():
        print("🎉 Success! The chatbot will now run in offline mode.")
        print("📝 You can now run: python main.py --city Paris --embedding-model huggingface")
    else:
        print("❌ Failed to fix .env file. Please check permissions.")

