import requests
from app.core.config import settings

def query_tencent(prompt: str, provider_model: str = "hunyuan-t1-latest"):
    base_url = settings.TENCENT_BASE_URL
    url = f"{base_url}/chat/completions"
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
