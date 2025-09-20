#!/usr/bin/env python3
"""
Test script for enhanced file upload and processing features
"""

import requests
import os
import tempfile
import zipfile
from pathlib import Path
import json

# Configuration
API_BASE_URL = "http://localhost:8000"
API_KEY = "single_unified_api_key"

def create_test_files():
    """Create test files for testing"""
    test_files = {}
    
    # Create test text file
    text_content = """
    Test Document for Multi LLM Chatbot
    
    This is a test document containing various types of information:
    
    Key Points:
    - File upload functionality
    - Batch processing
    - File conversion
    - ZIP archive support
    
    Contact Information:
    - Email: test@example.com
    - Phone: +1-555-0123
    - Address: 123 Test Street, Test City, TC 12345
    
    Important Dates:
    - Project Start: 2024-01-01
    - Deadline: 2024-12-31
    - Review Date: 2024-06-15
    
    Action Items:
    1. Test file upload
    2. Test batch processing
    3. Test file conversion
    4. Test ZIP operations
    """
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(text_content)
        test_files['text'] = f.name
    
    # Create test CSV file
    csv_content = """Name,Email,Phone,Department
John Doe,john@example.com,+1-555-0001,Engineering
Jane Smith,jane@example.com,+1-555-0002,Marketing
Bob Johnson,bob@example.com,+1-555-0003,Sales
Alice Brown,alice@example.com,+1-555-0004,HR"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_content)
        test_files['csv'] = f.name
    
    return test_files

def test_batch_upload():
    """Test batch file upload"""
    print("🧪 Testing Batch File Upload")
    print("-" * 40)
    
    # Create test files
    test_files = create_test_files()
    
    try:
        # Prepare files for upload
        files = []
        for file_type, file_path in test_files.items():
            with open(file_path, 'rb') as f:
                files.append(('files', (f"{file_type}_test.{file_path.split('.')[-1]}", f.read(), 'text/plain')))
        
        headers = {'Authorization': f'Bearer {API_KEY}'}
        
        # Upload files in batch
        response = requests.post(
            f"{API_BASE_URL}/batch/upload",
            files=files,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Batch upload successful!")
            print(f"   Total files: {result['results']['total_files']}")
            print(f"   Successful: {result['results']['successful']}")
            print(f"   Failed: {result['results']['failed']}")
            
            # Return file IDs for further testing
            file_ids = []
            for file_result in result['results']['results']:
                if file_result['status'] == 'success':
                    file_ids.append(file_result['file_id'])
            
            return file_ids
        else:
            print(f"❌ Batch upload failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return []
            
    except Exception as e:
        print(f"❌ Batch upload test failed: {e}")
        return []
    finally:
        # Clean up test files
        for file_path in test_files.values():
            if os.path.exists(file_path):
                os.unlink(file_path)

def test_file_conversion(file_ids):
    """Test file conversion"""
    print("\n🔄 Testing File Conversion")
    print("-" * 40)
    
    if not file_ids:
        print("❌ No files available for conversion")
        return []
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    
    # Test conversion (assuming we have text files)
    response = requests.post(
        f"{API_BASE_URL}/batch/convert",
        params={
            'file_ids': file_ids[:2],  # Convert first 2 files
            'target_format': 'pdf_to_txt'  # This will work for text files too
        },
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ File conversion successful!")
        print(f"   Converted files: {len(result['converted_files'])}")
        print(f"   Errors: {len(result['errors'])}")
        
        # Return converted file IDs
        converted_ids = [f['converted_file_id'] for f in result['converted_files']]
        return converted_ids
    else:
        print(f"❌ File conversion failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return []

def test_zip_operations(file_ids):
    """Test ZIP archive operations"""
    print("\n📦 Testing ZIP Operations")
    print("-" * 40)
    
    if not file_ids:
        print("❌ No files available for ZIP operations")
        return
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    
    # Test ZIP creation
    response = requests.post(
        f"{API_BASE_URL}/batch/zip",
        json=file_ids[:3],  # Create ZIP with first 3 files
        headers=headers
    )
    
    if response.status_code == 200:
        # Save ZIP file
        zip_path = "test_archive.zip"
        with open(zip_path, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ ZIP creation successful!")
        print(f"   ZIP file saved as: {zip_path}")
        print(f"   ZIP size: {len(response.content)} bytes")
        
        # Test ZIP extraction
        with open(zip_path, 'rb') as f:
            files = {'file': ('test_archive.zip', f, 'application/zip')}
            
            response = requests.post(
                f"{API_BASE_URL}/batch/extract-zip",
                files=files,
                headers=headers
            )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ ZIP extraction successful!")
            print(f"   Extracted files: {result['results']['successful']}")
        else:
            print(f"❌ ZIP extraction failed: {response.status_code}")
        
        # Clean up ZIP file
        if os.path.exists(zip_path):
            os.unlink(zip_path)
    else:
        print(f"❌ ZIP creation failed: {response.status_code}")
        print(f"   Error: {response.text}")

def test_metadata_export(file_ids):
    """Test metadata export"""
    print("\n📊 Testing Metadata Export")
    print("-" * 40)
    
    if not file_ids:
        print("❌ No files available for metadata export")
        return
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    
    response = requests.post(
        f"{API_BASE_URL}/batch/export-metadata",
        json=file_ids[:2],  # Export metadata for first 2 files
        headers=headers
    )
    
    if response.status_code == 200:
        # Save metadata file
        metadata_path = "test_metadata.json"
        with open(metadata_path, 'w') as f:
            f.write(response.text)
        
        print(f"✅ Metadata export successful!")
        print(f"   Metadata file saved as: {metadata_path}")
        
        # Parse and display metadata
        metadata = json.loads(response.text)
        print(f"   Exported {len(metadata)} files")
        for item in metadata:
            print(f"   - {item['filename']} ({item['mime_type']})")
        
        # Clean up metadata file
        if os.path.exists(metadata_path):
            os.unlink(metadata_path)
    else:
        print(f"❌ Metadata export failed: {response.status_code}")

def test_supported_conversions():
    """Test getting supported conversions"""
    print("\n🔧 Testing Supported Conversions")
    print("-" * 40)
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    
    response = requests.get(
        f"{API_BASE_URL}/batch/supported-conversions",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Supported conversions retrieved!")
        print(f"   Available conversions: {result['count']}")
        for conversion in result['supported_conversions']:
            print(f"   - {conversion}")
    else:
        print(f"❌ Failed to get supported conversions: {response.status_code}")

def test_batch_delete(file_ids):
    """Test batch file deletion"""
    print("\n🗑️ Testing Batch File Deletion")
    print("-" * 40)
    
    if not file_ids:
        print("❌ No files available for deletion")
        return
    
    headers = {'Authorization': f'Bearer {API_KEY}'}
    
    # Delete last 2 files
    files_to_delete = file_ids[-2:] if len(file_ids) >= 2 else file_ids
    
    response = requests.post(
        f"{API_BASE_URL}/batch/delete",
        json=files_to_delete,
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Batch deletion successful!")
        print(f"   Deleted files: {result['deleted_count']}")
        print(f"   Errors: {len(result['errors'])}")
    else:
        print(f"❌ Batch deletion failed: {response.status_code}")

def main():
    """Run all enhanced feature tests"""
    print("🚀 Enhanced Features Test Suite")
    print("=" * 50)
    
    # Test supported conversions
    test_supported_conversions()
    
    # Test batch upload
    file_ids = test_batch_upload()
    
    if file_ids:
        # Test file conversion
        converted_ids = test_file_conversion(file_ids)
        
        # Test ZIP operations
        test_zip_operations(file_ids)
        
        # Test metadata export
        test_metadata_export(file_ids)
        
        # Test batch delete (clean up)
        test_batch_delete(file_ids)
    
    print("\n" + "=" * 50)
    print("🎉 Enhanced features test completed!")
    print("\n💡 Next Steps:")
    print("1. Start the enhanced Streamlit frontend: streamlit run app_enhanced.py")
    print("2. Test the web interface for file upload and management")
    print("3. Try batch operations through the UI")

if __name__ == "__main__":
    main()
