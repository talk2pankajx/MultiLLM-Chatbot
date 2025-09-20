import cohere
from .base import BaseAdapter

class CohereAdapter(BaseAdapter):
    def __init__(self):
        super().__init__("cohere")
        self.client = cohere.Client(api_key=self.api_key)

    def get_llm(self, provider_model: str):
        """Get LLM instance - for compatibility with existing code"""
        return self

    def invoke(self, messages, **kwargs):
        """Invoke the model with messages"""
        # Convert LangChain messages to Cohere format
        conversation = []
        
        for msg in messages:
            if hasattr(msg, 'type'):
                if msg.type == 'human':
                    conversation.append({"role": "USER", "message": msg.content})
                elif msg.type == 'ai':
                    conversation.append({"role": "CHATBOT", "message": msg.content})
            else:
                # Fallback for dict-like messages
                if msg.get('role') == 'user':
                    conversation.append({"role": "USER", "message": msg.get('content')})
                elif msg.get('role') == 'assistant':
                    conversation.append({"role": "CHATBOT", "message": msg.get('content')})

        # Get the last user message
        user_message = None
        for msg in reversed(conversation):
            if msg["role"] == "USER":
                user_message = msg["message"]
                break
        
        if not user_message:
            user_message = "Hello"

        # Create the chat
        response = self.client.chat(
            model=provider_model,
            message=user_message,
            chat_history=conversation[:-1] if len(conversation) > 1 else [],
            temperature=kwargs.get('temperature', 0.7),
            max_tokens=kwargs.get('max_tokens', 1000)
        )
        
        # Return in LangChain format
        class MockResponse:
            def __init__(self, content):
                self.content = content
        
        return MockResponse(response.text)
