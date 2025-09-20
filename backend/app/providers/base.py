# app/providers/base.py
from typing import Dict, Any
import httpx

class GatewayClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    async def chat(self, provider: str, model: str, payload: Dict[str, Any]):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "X-Provider": provider,             # your gateway routes on this
            "X-Model": model                    # exact upstream model id
        }
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(f"{self.base_url}/v1/chat/completions",
                                  headers=headers, json=payload)
            r.raise_for_status()
            return r.json()
