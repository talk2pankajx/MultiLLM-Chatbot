#!/usr/bin/env python3
"""
Test script for the Unified Adapter
This tests how the unified adapter routes requests through a single proxy gateway
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.adapters.unified_adapter import unified_adapter
from app.core.config import settings
from langchain_core.messages import HumanMessage, SystemMessage

def test_unified_adapter():
    """Test the unified adapter with different providers"""
    print("🧪 Testing Unified Adapter with Proxy Gateway")
    print("=" * 60)
    
    # Check configuration
    print(f"Unified API Key: {settings.UNIFIED_API_KEY[:20]}...")
    print(f"Proxy Base URL: {unified_adapter.base_url}")
    print()
    
    # Test cases for different providers
    test_cases = [
        {
            "provider": "anthropic",
            "model": "claude-3-5-haiku-latest",
            "messages": [HumanMessage(content="What is 2+2?")]
        },
        {
            "provider": "openai", 
            "model": "gpt-4o-mini",
            "messages": [HumanMessage(content="What is 2+2?")]
        },
        {
            "provider": "mistral",
            "model": "mistral-large-latest", 
            "messages": [HumanMessage(content="What is 2+2?")]
        },
        {
            "provider": "google",
            "model": "gemini-1.5-flash",
            "messages": [HumanMessage(content="What is 2+2?")]
        },
        {
            "provider": "cohere",
            "model": "command-r-plus",
            "messages": [HumanMessage(content="What is 2+2?")]
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        provider = test_case["provider"]
        model = test_case["model"]
        messages = test_case["messages"]
        provider_model = f"{provider}/{model}"
        
        print(f"Test {i}: {provider.upper()} - {model}")
        print(f"  Provider Model: {provider_model}")
        
        try:
            response = unified_adapter.invoke(
                messages=messages,
                provider_model=provider_model,
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=100
            )
            
            print(f"  ✅ Success: {response.content[:50]}...")
            results.append(True)
            
        except Exception as e:
            print(f"  ❌ Failed: {e}")
            results.append(False)
        
        print()
    
    # Summary
    print("=" * 60)
    print("📊 Test Results Summary:")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All providers working through unified adapter!")
    else:
        print("⚠️ Some providers need attention.")
        print("\n💡 Troubleshooting Tips:")
        print("1. Check if your proxy gateway supports all providers")
        print("2. Verify the API key has access to all providers")
        print("3. Check the proxy gateway documentation for correct headers")
        print("4. Some providers might need different request formats")
    
    return passed == total

def test_proxy_headers():
    """Test what headers the proxy gateway expects"""
    print("\n🔍 Testing Proxy Gateway Headers")
    print("=" * 40)
    
    import requests
    
    # Test different header combinations
    test_headers = [
        {
            "name": "X-Provider + X-Model",
            "headers": {
                "Authorization": f"Bearer {settings.UNIFIED_API_KEY}",
                "Content-Type": "application/json",
                "X-Provider": "anthropic",
                "X-Model": "claude-3-5-haiku-latest"
            }
        },
        {
            "name": "Model in URL path",
            "headers": {
                "Authorization": f"Bearer {settings.UNIFIED_API_KEY}",
                "Content-Type": "application/json"
            }
        }
    ]
    
    payload = {
        "model": "anthropic/claude-3-5-haiku-latest",
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 10
    }
    
    for test in test_headers:
        print(f"Testing: {test['name']}")
        try:
            response = requests.post(
                "https://api.proxyxai.com/v1/chat/completions",
                headers=test["headers"],
                json=payload,
                timeout=10
            )
            print(f"  Status: {response.status_code}")
            if response.status_code == 200:
                print(f"  ✅ Success: {response.json()}")
            else:
                print(f"  ❌ Error: {response.text}")
        except Exception as e:
            print(f"  ❌ Exception: {e}")
        print()

def main():
    """Run all tests"""
    print("🚀 Unified Adapter Test Suite")
    print("=" * 60)
    
    # Test the unified adapter
    success = test_unified_adapter()
    
    # Test proxy headers
    test_proxy_headers()
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
