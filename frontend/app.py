import streamlit as st
import requests
import json
from typing import List, Dict, Any
import os
from datetime import datetime
import base64
from config import config

# Configuration
API_BASE_URL = config.API_BASE_URL
API_KEY = config.API_KEY

class FileAPI:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def upload_file(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Upload a file to the backend"""
        try:
            files = {'file': (filename, file_content)}
            headers = {"Authorization": f"Bearer {API_KEY}"}
            
            response = requests.post(
                f"{self.base_url}/upload",
                files=files,
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Upload failed: {response.status_code} - {response.text}"}
        except Exception as e:
            return {"error": f"Upload error: {str(e)}"}
    
    def list_files(self) -> Dict[str, Any]:
        """List all uploaded files"""
        try:
            response = requests.get(f"{self.base_url}/files", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Failed to list files: {response.status_code}"}
        except Exception as e:
            return {"error": f"List files error: {str(e)}"}
    
    def get_file(self, file_id: str) -> Dict[str, Any]:
        """Get file details"""
        try:
            response = requests.get(f"{self.base_url}/files/{file_id}", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Failed to get file: {response.status_code}"}
        except Exception as e:
            return {"error": f"Get file error: {str(e)}"}
    
    def delete_file(self, file_id: str) -> Dict[str, Any]:
        """Delete a file"""
        try:
            response = requests.delete(f"{self.base_url}/files/{file_id}", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Failed to delete file: {response.status_code}"}
        except Exception as e:
            return {"error": f"Delete file error: {str(e)}"}
    
    def search_files(self, query: str) -> Dict[str, Any]:
        """Search files"""
        try:
            response = requests.get(
                f"{self.base_url}/files/search",
                params={"query": query},
                headers=self.headers
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Search failed: {response.status_code}"}
        except Exception as e:
            return {"error": f"Search error: {str(e)}"}
    
    def get_supported_types(self) -> Dict[str, Any]:
        """Get supported file types"""
        try:
            response = requests.get(f"{self.base_url}/upload/supported-types", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Failed to get supported types: {response.status_code}"}
        except Exception as e:
            return {"error": f"Get supported types error: {str(e)}"}
    
    def chat_with_files(self, model_id: str, file_ids: List[str], message: str, include_content: bool = True) -> Dict[str, Any]:
        """Chat with files"""
        try:
            payload = {
                "model_id": model_id,
                "file_ids": file_ids,
                "message": message,
                "include_file_content": include_content
            }
            
            response = requests.post(
                f"{self.base_url}/chat/with-files",
                json=payload,
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Chat failed: {response.status_code} - {response.text}"}
        except Exception as e:
            return {"error": f"Chat error: {str(e)}"}
    
    def summarize_file(self, file_id: str, model_id: str) -> Dict[str, Any]:
        """Summarize a file"""
        try:
            response = requests.post(
                f"{self.base_url}/chat/summarize-file",
                params={"file_id": file_id, "model_id": model_id},
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Summarize failed: {response.status_code}"}
        except Exception as e:
            return {"error": f"Summarize error: {str(e)}"}
    
    def extract_info(self, file_id: str, model_id: str, info_type: str, custom_prompt: str = None) -> Dict[str, Any]:
        """Extract information from a file"""
        try:
            params = {
                "file_id": file_id,
                "model_id": model_id,
                "info_type": info_type
            }
            if custom_prompt:
                params["custom_prompt"] = custom_prompt
            
            response = requests.post(
                f"{self.base_url}/chat/extract-info",
                params=params,
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Extract failed: {response.status_code}"}
        except Exception as e:
            return {"error": f"Extract error: {str(e)}"}

class ChatAPI:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def get_models(self) -> List[str]:
        """Fetch available models from the API"""
        try:
            response = requests.get(f"{self.base_url}/models", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            else:
                st.warning(f"Could not fetch models from API. Status: {response.status_code}")
                return []
        except Exception as e:
            st.warning(f"Could not connect to API. Error: {str(e)}")
            return []
    
    def chat(self, model: str, messages: List[Dict[str, str]], stream: bool = False) -> str:
        """Send chat request to the API"""
        payload = {
            "model_id": model,
            "messages": messages,
            "stream": stream
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat",
                headers=self.headers,
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("content", "No response received")
            else:
                return f"❌ Error: HTTP {response.status_code} - {response.text}"
        except Exception as e:
            return f"❌ Connection Error: {str(e)}"
    
    def health_check(self) -> bool:
        """Check if the API is healthy"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            return response.status_code == 200
        except:
            return False

def init_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "file_api" not in st.session_state:
        st.session_state.file_api = FileAPI(API_BASE_URL, API_KEY)
    if "chat_api" not in st.session_state:
        st.session_state.chat_api = ChatAPI(API_BASE_URL, API_KEY)
    if "models" not in st.session_state:
        st.session_state.models = []
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []
    if "selected_files" not in st.session_state:
        st.session_state.selected_files = []

def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def file_management_page():
    """File management page"""
    st.header("📁 File Management")
    
    # File upload section
    st.subheader("📤 Upload Files")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_files = st.file_uploader(
            "Choose files to upload",
            accept_multiple_files=True,
            help="Supported formats: PDF, DOCX, TXT, CSV, Images (JPEG, PNG, GIF, WebP)"
        )
    
    with col2:
        if st.button("🔄 Refresh File List", use_container_width=True):
            st.rerun()
    
    # Upload files
    if uploaded_files:
        if st.button("📤 Upload All Files", type="primary", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Uploading {uploaded_file.name}...")
                
                result = st.session_state.file_api.upload_file(
                    uploaded_file.read(),
                    uploaded_file.name
                )
                
                if "error" in result:
                    st.error(f"Failed to upload {uploaded_file.name}: {result['error']}")
                else:
                    st.success(f"✅ {uploaded_file.name} uploaded successfully!")
                    st.session_state.uploaded_files.append(result)
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            status_text.text("Upload complete!")
            st.rerun()
    
    # File list section
    st.subheader("📋 Uploaded Files")
    
    # Get files from API
    files_data = st.session_state.file_api.list_files()
    
    if "error" in files_data:
        st.error(f"Failed to load files: {files_data['error']}")
    else:
        files = files_data.get("files", [])
        
        if not files:
            st.info("No files uploaded yet. Upload some files to get started!")
        else:
            # File search
            search_query = st.text_input("🔍 Search files", placeholder="Search by filename or content...")
            
            if search_query:
                search_results = st.session_state.file_api.search_files(search_query)
                if "error" not in search_results:
                    files = search_results.get("results", [])
                    st.info(f"Found {len(files)} files matching '{search_query}'")
            
            # Display files
            for file_data in files:
                with st.expander(f"📄 {file_data['filename']} ({format_file_size(file_data['size'])})"):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f"**Type:** {file_data['mime_type']}")
                        st.write(f"**Uploaded:** {file_data.get('uploaded_at', 'Unknown')}")
                        if file_data.get('content'):
                            content_preview = file_data['content'][:200] + "..." if len(file_data['content']) > 200 else file_data['content']
                            st.write(f"**Content Preview:** {content_preview}")
                    
                    with col2:
                        if st.button("🗑️ Delete", key=f"delete_{file_data['file_id']}"):
                            result = st.session_state.file_api.delete_file(file_data['file_id'])
                            if "error" in result:
                                st.error(f"Delete failed: {result['error']}")
                            else:
                                st.success("File deleted!")
                                st.rerun()
                    
                    with col3:
                        if st.button("📝 Summarize", key=f"summarize_{file_data['file_id']}"):
                            with st.spinner("Generating summary..."):
                                result = st.session_state.file_api.summarize_file(
                                    file_data['file_id'],
                                    "anthropic/claude-3-5-haiku-latest"
                                )
                                if "error" in result:
                                    st.error(f"Summarize failed: {result['error']}")
                                else:
                                    st.success("Summary generated!")
                                    st.write("**Summary:**")
                                    st.write(result['summary'])

def file_chat_page():
    """File chat page"""
    st.header("💬 Chat with Files")
    
    # Get files
    files_data = st.session_state.file_api.list_files()
    files = files_data.get("files", []) if "error" not in files_data else []
    
    if not files:
        st.warning("No files uploaded yet. Please upload some files first.")
        return
    
    # File selection
    st.subheader("📁 Select Files")
    
    file_options = {f"{f['filename']} ({format_file_size(f['size'])})": f['file_id'] for f in files}
    selected_file_names = st.multiselect(
        "Choose files to chat with:",
        options=list(file_options.keys()),
        default=st.session_state.selected_files
    )
    
    selected_file_ids = [file_options[name] for name in selected_file_names]
    st.session_state.selected_files = selected_file_ids
    
    if not selected_file_ids:
        st.info("Please select at least one file to chat with.")
        return
    
    # Model selection
    st.subheader("🤖 Select Model")
    
    if not st.session_state.models:
        st.session_state.models = st.session_state.chat_api.get_models()
    
    if st.session_state.models:
        providers = sorted(set([m.split("/")[0] for m in st.session_state.models]))
        selected_provider = st.selectbox("Choose a provider:", options=providers)
        filtered_models = [m for m in st.session_state.models if m.startswith(selected_provider + "/")]
        selected_model = st.selectbox("Choose a model:", options=filtered_models)
    else:
        selected_model = "anthropic/claude-3-5-haiku-latest"
        st.warning("Could not load models. Using default.")
    
    # Chat interface
    st.subheader("💭 Chat Interface")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask questions about your files..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner(f"🤔 {selected_model} is analyzing your files..."):
                response = st.session_state.file_api.chat_with_files(
                    model_id=selected_model,
                    file_ids=selected_file_ids,
                    message=prompt,
                    include_content=True
                )
                
                if "error" in response:
                    st.error(f"Chat failed: {response['error']}")
                    response_content = f"❌ Error: {response['error']}"
                else:
                    response_content = response['response']
                    st.markdown(response_content)
        
        # Add AI response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response_content})
        
        # Show file summaries
        if "file_summaries" in response:
            with st.expander("📄 Files Used in This Response"):
                for file_summary in response['file_summaries']:
                    st.write(f"**{file_summary['filename']}** ({file_summary['mime_type']})")
                    st.write(f"Content preview: {file_summary['content_preview']}")
        
        st.rerun()

def information_extraction_page():
    """Information extraction page"""
    st.header("🔍 Information Extraction")
    
    # Get files
    files_data = st.session_state.file_api.list_files()
    files = files_data.get("files", []) if "error" not in files_data else []
    
    if not files:
        st.warning("No files uploaded yet. Please upload some files first.")
        return
    
    # File selection
    file_options = {f"{f['filename']} ({format_file_size(f['size'])})": f['file_id'] for f in files}
    selected_file_name = st.selectbox("Choose a file:", options=list(file_options.keys()))
    selected_file_id = file_options[selected_file_name]
    
    # Model selection
    if st.session_state.models:
        providers = sorted(set([m.split("/")[0] for m in st.session_state.models]))
        selected_provider = st.selectbox("Choose a provider:", options=providers, key="extract_provider")
        filtered_models = [m for m in st.session_state.models if m.startswith(selected_provider + "/")]
        selected_model = st.selectbox("Choose a model:", options=filtered_models, key="extract_model")
    else:
        selected_model = "anthropic/claude-3-5-haiku-latest"
    
    # Extraction type
    extraction_types = {
        "key_points": "Key Points and Main Ideas",
        "dates": "Dates and Deadlines",
        "names": "Names (People, Companies, Organizations)",
        "numbers": "Numbers and Statistics",
        "contact_info": "Contact Information",
        "action_items": "Action Items and Tasks",
        "custom": "Custom Extraction"
    }
    
    selected_type = st.selectbox("What information would you like to extract?", options=list(extraction_types.keys()), format_func=lambda x: extraction_types[x])
    
    custom_prompt = None
    if selected_type == "custom":
        custom_prompt = st.text_area("Enter your custom extraction prompt:", placeholder="e.g., Extract all email addresses and phone numbers from this document")
    
    if st.button("🔍 Extract Information", type="primary"):
        with st.spinner("Extracting information..."):
            result = st.session_state.file_api.extract_info(
                file_id=selected_file_id,
                model_id=selected_model,
                info_type=selected_type,
                custom_prompt=custom_prompt
            )
            
            if "error" in result:
                st.error(f"Extraction failed: {result['error']}")
            else:
                st.success("Information extracted successfully!")
                st.write("**Extracted Information:**")
                st.write(result['extracted_info'])

def main():
    st.set_page_config(
        page_title="Multi LLM Chatbot with File Support",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    init_session_state()
    
    # Header
    st.title("🤖 Multi LLM Chatbot with File Support")
    st.markdown("*Chat with multiple LLM providers and analyze uploaded files*")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Status
        st.subheader("🔌 API Status")
        if st.session_state.chat_api.health_check():
            st.success("✅ API Connected")
        else:
            st.error("❌ API Disconnected")
            st.info(f"Make sure your API is running on {API_BASE_URL}")
        
        # Navigation
        st.subheader("🧭 Navigation")
        page = st.radio(
            "Choose a page:",
            ["💬 Regular Chat", "📁 File Management", "💬 Chat with Files", "🔍 Information Extraction"]
        )
        
        # Chat controls
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        # Statistics
        st.subheader("📊 Statistics")
        total_messages = len(st.session_state.messages)
        user_messages = len([m for m in st.session_state.messages if m["role"] == "user"])
        assistant_messages = len([m for m in st.session_state.messages if m["role"] == "assistant"])
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total", total_messages)
            st.metric("You", user_messages)
        with col2:
            st.metric("AI", assistant_messages)
    
    # Main content based on selected page
    if page == "💬 Regular Chat":
        # Regular chat functionality (simplified version of original)
        st.header("💭 Regular Chat")
        
        # Model selection
        if not st.session_state.models:
            st.session_state.models = st.session_state.chat_api.get_models()
        
        if st.session_state.models:
            providers = sorted(set([m.split("/")[0] for m in st.session_state.models]))
            selected_provider = st.selectbox("Choose a provider:", options=providers, key="regular_provider")
            filtered_models = [m for m in st.session_state.models if m.startswith(selected_provider + "/")]
            selected_model = st.selectbox("Choose a model:", options=filtered_models, key="regular_model")
        else:
            selected_model = "anthropic/claude-3-5-haiku-latest"
            st.warning("Could not load models. Using default.")
        
        # Chat interface
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
        if prompt := st.chat_input("Type your message here..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.markdown(prompt)
            
            with st.chat_message("assistant"):
                with st.spinner(f"🤔 {selected_model} is thinking..."):
                    response = st.session_state.chat_api.chat(
                        model=selected_model,
                        messages=st.session_state.messages
                    )
                    st.markdown(response)
            
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    
    elif page == "📁 File Management":
        file_management_page()
    
    elif page == "💬 Chat with Files":
        file_chat_page()
    
    elif page == "🔍 Information Extraction":
        information_extraction_page()
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.caption("🚀 **API Shield** - Multi LLM Gateway with File Support")
    with col2:
        st.caption(f"🔗 Backend: {API_BASE_URL}")
    with col3:
        st.caption("⚡ Powered by Streamlit")

if __name__ == "__main__":
    main()