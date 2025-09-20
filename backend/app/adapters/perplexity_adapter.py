import requests
from app.core.config import settings

# Updated to use proxy base URL
def query_perplexity(prompt: str, provider_model: str = "pplx-7b-online"):
    url = f"{settings.PERPLEXITY_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.PERPLEXITY_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": provider_model,
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
