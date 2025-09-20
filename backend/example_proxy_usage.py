#!/usr/bin/env python3
"""
Example: How to use a single API key and base URL for multiple providers
This demonstrates the correct approach for proxy gateway usage
"""

import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Your unified configuration
UNIFIED_API_KEY = os.getenv("UNIFIED_API_KEY", "single_unified_api_key")
PROXY_BASE_URL = "https://api.proxyxai.com/v1"

def test_provider(provider: str, model: str, message: str = "Hello, how are you?"):
    """
    Test a specific provider through the proxy gateway
    """
    print(f"\n🧪 Testing {provider.upper()} - {model}")
    print("-" * 50)
    
    url = f"{PROXY_BASE_URL}/chat/completions"
    
    # Method 1: Use X-Provider and X-Model headers
    headers = {
        "Authorization": f"Bearer {UNIFIED_API_KEY}",
        "Content-Type": "application/json",
        "X-Provider": provider,  # Tell proxy which provider to use
        "X-Model": model        # Tell proxy which model to use
    }
    
    payload = {
        "model": f"{provider}/{model}",  # Some proxies expect this format
        "messages": [{"role": "user", "content": message}],
        "max_tokens": 100,
        "temperature": 0.7
    }
    
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    print(f"Payload: {payload}")
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            print(f"✅ Success: {content}")
            return True
        else:
            print(f"❌ Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    """Test multiple providers through the proxy"""
    print("🚀 Proxy Gateway Test")
    print("=" * 60)
    print(f"API Key: {UNIFIED_API_KEY[:20]}...")
    print(f"Base URL: {PROXY_BASE_URL}")
    
    # Test different providers
    test_cases = [
        ("anthropic", "claude-3-5-haiku-latest"),
        ("openai", "gpt-4o-mini"),
        ("mistral", "mistral-large-latest"),
        ("google", "gemini-1.5-flash"),
        ("cohere", "command-r-plus")
    ]
    
    results = []
    for provider, model in test_cases:
        success = test_provider(provider, model)
        results.append(success)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Results Summary:")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All providers working through proxy!")
    else:
        print("⚠️ Some providers failed.")
        print("\n💡 Common Issues:")
        print("1. Proxy might not support all providers")
        print("2. Different header format required")
        print("3. Model names might be different")
        print("4. API key might not have access to all providers")

if __name__ == "__main__":
    main()
