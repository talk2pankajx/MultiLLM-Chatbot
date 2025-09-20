import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class FrontendConfig:
    # API Configuration
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
    API_KEY = os.getenv("UNIFIED_API_KEY", "single_unified_api_key")
    
    # Streamlit Configuration
    PAGE_TITLE = "Multi LLM Chatbot"
    PAGE_ICON = "🤖"
    LAYOUT = "wide"
    
    # Chat Configuration
    MAX_MESSAGES = 100  # Maximum number of messages to keep in memory
    TIMEOUT = 30  # API request timeout in seconds
    
    # Model Configuration
    DEFAULT_MODEL = "openai/gpt-4o-mini"  # Default model to select
    
    # UI Configuration
    SIDEBAR_EXPANDED = True
    SHOW_STATISTICS = True
    ENABLE_EXPORT = True

# Create global config instance
config = FrontendConfig()