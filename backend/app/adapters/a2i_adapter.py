import requests
from app.core.config import settings

def query_ai21(prompt: str, provider_model: str = "j2-ultra"):
    base_url = settings.AI21_BASE_URL
    url = f"{base_url}/{provider_model}/complete"
    headers = {
        "Authorization": f"Bearer {settings.UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "prompt": prompt,
        "numResults": 1,
        "maxTokens": 500,
        "temperature": 0.7,
        "topKReturn": 0,
        "topP": 1
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["completions"][0]["data"]["text"]
