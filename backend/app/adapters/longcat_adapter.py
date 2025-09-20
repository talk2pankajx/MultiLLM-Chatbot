import requests
from .base import BaseAdapter

class LongcatAdapter(BaseAdapter):
    def __init__(self):
        super().__init__("longcat")

    def query(self, prompt: str, provider_model: str = "longcat-13b-16k"):
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": provider_model,
            "messages": [{"role": "user", "content": prompt}]
        }
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
