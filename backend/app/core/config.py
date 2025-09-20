import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_API_KEY = os.getenv("UNIFIED_API_KEY", "single_unified_api_key")
    UNIFIED_API_KEY = os.getenv("UNIFIED_API_KEY", "single_unified_api_key")
    GATEWAY_BASE_URL = os.getenv("GATEWAY_BASE_URL", "http://localhost:8001")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.proxyxai.com/v1")
    XAI_BASE_URL = os.getenv("XAI_BASE_URL", "https://api.proxyxai.com/v1")
    MISTRAL_BASE_URL = os.getenv("MISTRAL_BASE_URL", "https://api.proxyxai.com/v1")
    ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://api.proxyxai.com/v1")
    PERPLEXITY_BASE_URL = os.getenv("PERPLEXITY_BASE_URL", "https://api.proxyxai.com/v1")

    # For backwards compatibility, also set individual API keys
    OPENAI_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    ANTHROPIC_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    PERPLEXITY_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    MISTRAL_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    GOOGLE_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    COHERE_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.proxyxai.com/v1")
    DEEPSEEK_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    ALIYUN_BASE_URL = os.getenv("ALIYUN_BASE_URL", "https://api.proxyxai.com/v1")
    AMAZON_BASE_URL = os.getenv("AMAZON_BASE_URL", "https://api.proxyxai.com/v1")
    BAIDU_BASE_URL = os.getenv("BAIDU_BASE_URL", "https://api.proxyxai.com/v1")
    DOUBAO_BASE_URL = os.getenv("DOUBAO_BASE_URL", "https://api.proxyxai.com/v1")
    LONGCAT_BASE_URL = os.getenv("LONGCAT_BASE_URL", "https://api.proxyxai.com/v1")
    QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://api.proxyxai.com/v1")
    TENCENT_BASE_URL = os.getenv("TENCENT_BASE_URL", "https://api.proxyxai.com/v1")
    WRITER_BASE_URL = os.getenv("WRITER_BASE_URL", "https://api.proxyxai.com/v1")
    AI21_BASE_URL = os.getenv("AI21_BASE_URL", "https://api.proxyxai.com/v1")
    AI21_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")
    GROK_API_KEY = os.getenv("UNIFIED_API_KEY", "super-secret-key")

settings = Settings()
