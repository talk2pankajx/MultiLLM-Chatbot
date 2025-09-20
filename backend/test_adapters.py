#!/usr/bin/env python3
"""
Test script to verify that all adapters work correctly with proxy base URLs
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.adapters.claude_adapter import ClaudeAdapter
from app.adapters.open_ai_adapter import get_openai_llm
from app.adapters.gemini_adapter import GeminiAdapter
from app.adapters.cohere_adapter import CohereAdapter
from app.adapters.mistral_adapter import get_mistral_llm
from app.core.config import settings

def test_claude_adapter():
    """Test Claude adapter with proxy base URL"""
    print("Testing Claude Adapter...")
    try:
        adapter = ClaudeAdapter()
        print(f"✓ Claude adapter initialized with base URL: {adapter.base_url}")
        
        # Test with a simple message
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="Hello, how are you?")]
        
        response = adapter.invoke(messages, provider_model="claude-3-5-haiku-latest")
        print(f"✓ Claude response: {response.content[:100]}...")
        return True
    except Exception as e:
        print(f"✗ Claude adapter failed: {e}")
        return False

def test_openai_adapter():
    """Test OpenAI adapter with proxy base URL"""
    print("\nTesting OpenAI Adapter...")
    try:
        llm = get_openai_llm("gpt-4o-mini")
        print(f"✓ OpenAI adapter initialized")
        
        # Test with a simple message
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="Hello, how are you?")]
        
        response = llm.invoke(messages)
        print(f"✓ OpenAI response: {response.content[:100]}...")
        return True
    except Exception as e:
        print(f"✗ OpenAI adapter failed: {e}")
        return False

def test_gemini_adapter():
    """Test Gemini adapter"""
    print("\nTesting Gemini Adapter...")
    try:
        adapter = GeminiAdapter()
        print(f"✓ Gemini adapter initialized")
        
        # Test with a simple message
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="Hello, how are you?")]
        
        response = adapter.invoke(messages, provider_model="gemini-1.5-flash")
        print(f"✓ Gemini response: {response.content[:100]}...")
        return True
    except Exception as e:
        print(f"✗ Gemini adapter failed: {e}")
        return False

def test_cohere_adapter():
    """Test Cohere adapter"""
    print("\nTesting Cohere Adapter...")
    try:
        adapter = CohereAdapter()
        print(f"✓ Cohere adapter initialized")
        
        # Test with a simple message
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="Hello, how are you?")]
        
        response = adapter.invoke(messages, provider_model="command-r-plus")
        print(f"✓ Cohere response: {response.content[:100]}...")
        return True
    except Exception as e:
        print(f"✗ Cohere adapter failed: {e}")
        return False

def test_mistral_adapter():
    """Test Mistral adapter"""
    print("\nTesting Mistral Adapter...")
    try:
        llm = get_mistral_llm("mistral-large-latest")
        print(f"✓ Mistral adapter initialized")
        
        # Test with a simple message
        from langchain_core.messages import HumanMessage
        messages = [HumanMessage(content="Hello, how are you?")]
        
        response = llm.invoke(messages)
        print(f"✓ Mistral response: {response.content[:100]}...")
        return True
    except Exception as e:
        print(f"✗ Mistral adapter failed: {e}")
        return False

def main():
    """Run all adapter tests"""
    print("🧪 Testing Adapters with Proxy Base URLs")
    print("=" * 50)
    
    # Check configuration
    print(f"Unified API Key: {settings.UNIFIED_API_KEY[:20]}...")
    print(f"OpenAI Base URL: {settings.OPENAI_BASE_URL}")
    print(f"Anthropic Base URL: {settings.ANTHROPIC_BASE_URL}")
    print(f"Mistral Base URL: {settings.MISTRAL_BASE_URL}")
    print()
    
    # Run tests
    tests = [
        test_claude_adapter,
        test_openai_adapter,
        test_gemini_adapter,
        test_cohere_adapter,
        test_mistral_adapter
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All adapters are working correctly!")
    else:
        print("⚠️ Some adapters need attention.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)