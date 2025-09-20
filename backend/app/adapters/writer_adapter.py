import requests
from app.core.config import settings

def query_writer(prompt: str, provider_model: str = "palmyra-x4"):
    url = f"{settings.GATEWAY_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.UNIFIED_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": provider_model,
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
