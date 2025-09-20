from app.core.config import settings

class BaseAdapter:
    def __init__(self, provider_name: str):
        self.provider_name = provider_name
        self.base_url = getattr(settings, f"{provider_name.upper()}_BASE_URL", "https://api.proxyxai.com/v1")
        self.api_key = settings.UNIFIED_API_KEY
