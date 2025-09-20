"""
Unified Adapter for Proxy Gateway
This adapter uses a single base URL and API key to route requests to different providers
"""

import requests
import json
from typing import List, Dict, Any, Optional
from .base import BaseAdapter

class UnifiedAdapter(BaseAdapter):
    """
    Unified adapter that routes all requests through a single proxy gateway
    """
    
    def __init__(self):
        super().__init__("unified")
        # Use the proxy gateway as the base URL
        self.base_url = "https://api.proxyxai.com/v1"
        self.api_key = self.api_key  # This comes from BaseAdapter (UNIFIED_API_KEY)
    
    def _make_request(self, provider: str, model: str, messages: List[Dict], **kwargs) -> str:
        """
        Make a unified request to the proxy gateway
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Provider": provider,  # Tell the proxy which provider to use
            "X-Model": model        # Tell the proxy which model to use
        }
        
        # Convert messages to the format expected by the proxy
        payload = {
            "model": f"{provider}/{model}",  # Some proxies expect this format
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 1000),
            "stream": kwargs.get("stream", False)
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Proxy gateway request failed: {e}")
        except KeyError as e:
            raise Exception(f"Unexpected response format from proxy: {e}")
    
    def invoke(self, messages, provider_model: str, **kwargs) -> Any:
        """
        Invoke the model through the proxy gateway
        """
        # Convert LangChain messages to standard format
        standard_messages = []
        
        for msg in messages:
            if hasattr(msg, 'type'):
                if msg.type == 'system':
                    standard_messages.append({"role": "system", "content": msg.content})
                elif msg.type == 'human':
                    standard_messages.append({"role": "user", "content": msg.content})
                elif msg.type == 'ai':
                    standard_messages.append({"role": "assistant", "content": msg.content})
            else:
                # Fallback for dict-like messages
                standard_messages.append({
                    "role": msg.get('role', 'user'),
                    "content": msg.get('content', str(msg))
                })
        
        # Extract provider and model from provider_model
        try:
            provider, model = provider_model.split('/', 1)
        except ValueError:
            raise ValueError(f"Invalid model format: {provider_model}. Expected 'provider/model'")
        
        # Make the request through the proxy
        response_content = self._make_request(provider, model, standard_messages, **kwargs)
        
        # Return in LangChain format
        class MockResponse:
            def __init__(self, content):
                self.content = content
        
        return MockResponse(response_content)

# Create a global instance
unified_adapter = UnifiedAdapter()
