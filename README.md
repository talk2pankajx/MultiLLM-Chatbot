# 🤖 API Shield - Multi LLM Chatbot

A unified gateway and chat interface for multiple Large Language Model providers, built with FastAPI and Streamlit.

## 🌟 Features

### Backend API
- **Multi-Provider Support**: OpenAI, Anthropic, Perplexity, Mistral, Google, Cohere, DeepSeek, AI21, xAI
- **Unified API Interface**: Single API key and endpoint for all providers
- **Model Registry**: Centralized model configuration and discovery
- **RESTful API**: Clean REST endpoints with OpenAPI documentation
- **Authentication**: Secure API key-based authentication
- **File Upload**: Support for document processing (TODO: complete implementation)

### Frontend Interface
- **Beautiful UI**: Modern Streamlit interface with chat functionality
- **Real-time Chat**: Interactive conversation with any supported model
- **Model Switching**: Easy switching between different LLM providers and models
- **Export Functionality**: Download chat history as JSON
- **Statistics Dashboard**: View chat metrics and model information
- **API Status Monitoring**: Real-time backend connectivity status

## 🏗️ Architecture

```
api_shid/
├── backend/                 # FastAPI backend application
│   ├── app/
│   │   ├── adapters/       # Provider-specific adapters
│   │   ├── core/           # Core configuration and settings
│   │   ├── routes/         # API route handlers
│   │   ├── services/       # Business logic and LLM routing
│   │   ├── utils/          # Utility functions and authentication
│   │   ├── main.py         # FastAPI application entry point
│   │   └── schemas.py      # Pydantic data models
│   └── config/
│       └── model.yaml      # Model registry configuration
├── frontend/               # Streamlit frontend application
│   ├── app.py             # Main Streamlit application
│   ├── config.py          # Frontend configuration
│   └── README.md          # Frontend documentation
├── .env                   # Environment variables
├── requirements.txt       # Backend dependencies
└── start_app.ps1         # Application startup script
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Conda (recommended) or pip
- Your unified API key

### 1. Environment Setup
```powershell
# Clone or navigate to the project directory
cd D:\harish\api_shid

# Activate your conda environment
conda activate mixed  # or your preferred environment

# Install dependencies
pip install -r requirements.txt
pip install streamlit  # for frontend
```

### 2. Configuration
Your `.env` file is already configured with:
```env
UNIFIED_API_KEY="Single_unified_key"
GATEWAY_BASE_URL=http://localhost:8001
```

### 3. Start the Application

#### Option 1: Use the startup script (Recommended)
```powershell
.\start_app.ps1
```

#### Option 2: Cross-platform Python launcher (Alternative)
```bash
# Works on Windows, macOS, and Linux
python scripts/start_all.py

# With custom ports
python scripts/start_all.py --backend-port 8000 --frontend-port 8501

# Skip dependency check
python scripts/start_all.py --skip-deps

# Don't auto-open browser
python scripts/start_all.py --no-browser
```

#### Option 3: Manual startup
```powershell
# Terminal 1: Start the backend
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Start the frontend
cd frontend
streamlit run app.py
```

### 4. Access the Application
- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Usage

### Using the Frontend
1. Open http://localhost:8501 in your browser
2. Check the API status in the sidebar (should show ✅ API Connected)
3. Select a model from the dropdown menu
4. Start chatting with your chosen LLM
5. Use the sidebar controls to clear chat, export history, or view statistics

### Using the API Directly
```python
import requests

# List available models
response = requests.get(
    "http://localhost:8000/models",
    headers={"Authorization": "Bearer your-api-key"}
)

# Send a chat message
response = requests.post(
    "http://localhost:8000/chat",
    headers={"Authorization": "Bearer your-api-key"},
    json={
        "model_id": "openai/gpt-4o-mini",
        "messages": [{"role": "user", "content": "Hello!"}],
        "stream": False
    }
)
```

## 📚 Supported Models

| Provider | Models | Capabilities |
|----------|--------|--------------|
| **OpenAI** | gpt-4o, gpt-4o-mini, o4-mini | Text, Vision, Tools, Reasoning |
| **Anthropic** | claude-sonnet-4, claude-opus-4-1, claude-haiku-3.5 | Text, Vision, Tools, Long Context |
| **Perplexity** | sonar, sonar-pro, sonar-reasoning, sonar-deep-research | Text, Web Search, Reasoning |
| **Mistral** | large, small, pixtral, codestral | Text, Vision, Code, Tools |
| **xAI** | grok-4, grok-3-mini, grok-code-fast | Text, Web, Code, Reasoning |
| **Google** | gemini-1.5-pro, gemini-1.5-flash | Text, Vision, Tools, Long Context |
| **Cohere** | command-r-plus, command-r, command-a, command-a-vision | Text, Tools, Retrieval, Agents |
| **DeepSeek** | chat, reasoner | Text, Reasoning, Tools |
| **AI21** | jamba-large, jamba-mini | Text, Tools, Long Context |

## 🛠️ API Endpoints

- `GET /` - Health check
- `GET /models` - List available models
- `POST /chat` - Send chat messages
- `POST /upload` - Upload files (basic implementation)

## 🔑 Authentication

All API endpoints require authentication using the `Authorization` header:
```
Authorization: Bearer your-api-key
```

## 🐛 Troubleshooting

### Backend Issues
- **Import Errors**: Ensure you're in the `backend` directory when starting the API
- **Port Conflicts**: Change the port in the uvicorn command if 8000 is busy
- **Module Not Found**: Check that all dependencies are installed in your environment

### Frontend Issues
- **API Connection Failed**: Ensure the backend is running on port 8000
- **Model Loading Issues**: Check the backend logs and try refreshing models
- **Streamlit Errors**: Ensure streamlit is installed and you're in the frontend directory

### General Issues
- **Environment Variables**: Make sure your `.env` file is in the root directory
- **API Key Issues**: Verify your unified API key is correctly set
- **Network Issues**: Check firewall settings if accessing from other machines

## 🚧 Development

### Adding New Providers
1. Create a new adapter in `backend/app/adapters/`
2. Add the provider to `llm_router.py`
3. Update the model configuration in `model.yaml`
4. Test the integration

### Extending the Frontend
- Modify `frontend/app.py` for UI changes
- Update `frontend/config.py` for configuration options
- Add new features using Streamlit components

## 📝 License

This project is open source. Feel free to use and modify as needed.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check the backend logs for detailed error messages