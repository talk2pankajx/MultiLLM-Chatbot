# Multi LLM Chatbot Frontend

A beautiful Streamlit frontend for the Multi LLM Chatbot API that provides a unified interface to chat with multiple LLM providers.

## Features

🤖 **Multi-Model Support**: Chat with models from OpenAI, Anthropic, Perplexity, Mistral, Google, Cohere, and more
💬 **Real-time Chat**: Interactive chat interface with message history
📊 **Statistics**: View chat statistics and model information
💾 **Export**: Download chat history as JSON
🔄 **Model Switching**: Easily switch between different LLM models
🎯 **Provider Info**: See which provider and model you're using
✅ **API Status**: Real-time API connection monitoring

## Installation

1. Make sure you have Python 3.8+ installed
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

The frontend uses configuration from:
1. Environment variables (`.env` file)
2. Default configuration in `config.py`

Key configuration options:
- `API_BASE_URL`: Backend API URL (default: http://localhost:8000)
- `UNIFIED_API_KEY`: Your unified API key for authentication

## Running the Frontend

1. Make sure your backend API is running on `http://localhost:8000`
2. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
3. Open your browser to `http://localhost:8501`

## Usage

1. **API Status**: Check the sidebar to ensure the API is connected
2. **Select Model**: Choose your preferred LLM model from the dropdown
3. **Start Chatting**: Type your message in the chat input
4. **Export Chat**: Download your conversation history
5. **Clear Chat**: Reset the conversation
6. **View Statistics**: See message counts and model info

## Model Providers

The frontend supports models from these providers:
- **OpenAI**: GPT-4o, GPT-4o-mini, o4-mini
- **Anthropic**: Claude Sonnet-4, Claude Opus-4-1, Claude Haiku-3.5
- **Perplexity**: Sonar, Sonar Pro, Sonar Reasoning
- **Mistral**: Large, Small, Pixtral, Codestral
- **xAI**: Grok-4, Grok-3-mini, Grok Code Fast
- **Google**: Gemini 1.5 Pro, Gemini 1.5 Flash
- **Cohere**: Command R+, Command R, Command A
- **DeepSeek**: Chat, Reasoner
- **AI21**: Jamba Large, Jamba Mini

## Troubleshooting

### API Connection Issues
- Ensure the backend API is running on the correct port
- Check that your API key is correctly set
- Verify the API_BASE_URL in your configuration

### Model Loading Issues
- Click "Refresh Models" to reload the model list
- Check API connectivity
- Verify the backend has the correct model configurations

### Chat Issues
- Ensure you've selected a model before chatting
- Check API logs for any errors
- Verify your API key has the correct permissions