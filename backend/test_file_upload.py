#!/usr/bin/env python3
"""
Test script for file upload and processing functionality
"""

import requests
import os
import tempfile
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
API_KEY = "single_unified_api_key"

def test_file_upload():
    """Test file upload functionality"""
    print("🧪 Testing File Upload Functionality")
    print("=" * 50)
    
    # Create a test text file
    test_content = """
    This is a test document for the Multi LLM Chatbot.
    
    Key Information:
    - Project: API Shield Multi LLM Chatbot
    - Features: File upload, processing, and chat
    - Supported formats: PDF, DOCX, TXT, Images
    - Date: 2024
    - Status: Active Development
    
    Contact Information:
    - Email: test@example.com
    - Phone: +1-555-0123
    
    Action Items:
    1. Test file upload
    2. Test file processing
    3. Test chat with files
    4. Test file summarization
    """
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_file:
        temp_file.write(test_content)
        temp_file_path = temp_file.name
    
    try:
        # Test file upload
        print("📤 Uploading test file...")
        with open(temp_file_path, 'rb') as f:
            files = {'file': ('test_document.txt', f, 'text/plain')}
            headers = {'Authorization': f'Bearer {API_KEY}'}
            
            response = requests.post(
                f"{API_BASE_URL}/upload",
                files=files,
                headers=headers
            )
        
        if response.status_code == 200:
            upload_data = response.json()
            print(f"✅ File uploaded successfully!")
            print(f"   File ID: {upload_data['file_id']}")
            print(f"   Filename: {upload_data['filename']}")
            print(f"   Size: {upload_data['size']} bytes")
            print(f"   Content Type: {upload_data['content_type']}")
            
            file_id = upload_data['file_id']
            
            # Test file listing
            print("\n📋 Listing uploaded files...")
            response = requests.get(
                f"{API_BASE_URL}/files",
                headers=headers
            )
            
            if response.status_code == 200:
                files_data = response.json()
                print(f"✅ Found {files_data['count']} files")
                for file_info in files_data['files']:
                    print(f"   - {file_info['filename']} ({file_info['file_id']})")
            
            # Test file summarization
            print(f"\n📝 Summarizing file {file_id}...")
            response = requests.post(
                f"{API_BASE_URL}/chat/summarize-file",
                params={
                    'file_id': file_id,
                    'model_id': 'anthropic/claude-3-5-haiku-latest'
                },
                headers=headers
            )
            
            if response.status_code == 200:
                summary_data = response.json()
                print("✅ File summarized successfully!")
                print(f"   Summary: {summary_data['summary'][:200]}...")
            
            # Test chat with file
            print(f"\n💬 Chatting with file {file_id}...")
            chat_data = {
                'model_id': 'anthropic/claude-3-5-haiku-latest',
                'file_ids': [file_id],
                'message': 'What are the key action items mentioned in this document?',
                'include_file_content': True
            }
            
            response = requests.post(
                f"{API_BASE_URL}/chat/with-files",
                json=chat_data,
                headers=headers
            )
            
            if response.status_code == 200:
                chat_response = response.json()
                print("✅ Chat with file successful!")
                print(f"   Response: {chat_response['response'][:200]}...")
            
            # Test information extraction
            print(f"\n🔍 Extracting contact information from file {file_id}...")
            response = requests.post(
                f"{API_BASE_URL}/chat/extract-info",
                params={
                    'file_id': file_id,
                    'model_id': 'anthropic/claude-3-5-haiku-latest',
                    'info_type': 'contact_info'
                },
                headers=headers
            )
            
            if response.status_code == 200:
                extract_data = response.json()
                print("✅ Information extraction successful!")
                print(f"   Extracted Info: {extract_data['extracted_info'][:200]}...")
            
            return True
            
        else:
            print(f"❌ File upload failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
        
    finally:
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)

def test_supported_types():
    """Test getting supported file types"""
    print("\n📋 Testing supported file types...")
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    response = requests.get(
        f"{API_BASE_URL}/upload/supported-types",
        headers=headers
    )
    
    if response.status_code == 200:
        types_data = response.json()
        print(f"✅ Found {types_data['count']} supported file types:")
        for mime_type in types_data['supported_types']:
            print(f"   - {mime_type}")
        return True
    else:
        print(f"❌ Failed to get supported types: {response.status_code}")
        return False

def main():
    """Run all file upload tests"""
    print("🚀 File Upload Test Suite")
    print("=" * 50)
    
    # Test supported types
    types_success = test_supported_types()
    
    # Test file upload and processing
    upload_success = test_file_upload()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"Supported Types: {'✅' if types_success else '❌'}")
    print(f"File Upload & Processing: {'✅' if upload_success else '❌'}")
    
    if types_success and upload_success:
        print("🎉 All file upload tests passed!")
    else:
        print("⚠️ Some tests failed.")
    
    return types_success and upload_success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
