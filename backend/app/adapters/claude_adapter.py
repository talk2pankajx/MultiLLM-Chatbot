from anthropic import Anthropic
from .base import BaseAdapter

class ClaudeAdapter(BaseAdapter):
    def __init__(self):
        super().__init__("anthropic")
        self.client = Anthropic(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def get_llm(self, provider_model: str):
        """Get LLM instance - for compatibility with existing code"""
        return self

    def invoke(self, messages, **kwargs):
        """Invoke the model with messages"""
        # Convert LangChain messages to Anthropic format
        system_message = None
        conversation_messages = []
        
        for msg in messages:
            if hasattr(msg, 'type'):
                if msg.type == 'system':
                    system_message = msg.content
                elif msg.type == 'human':
                    conversation_messages.append({"role": "user", "content": msg.content})
                elif msg.type == 'ai':
                    conversation_messages.append({"role": "assistant", "content": msg.content})
            else:
                # Fallback for dict-like messages
                if msg.get('role') == 'system':
                    system_message = msg.get('content')
                elif msg.get('role') == 'user':
                    conversation_messages.append({"role": "user", "content": msg.get('content')})
                elif msg.get('role') == 'assistant':
                    conversation_messages.append({"role": "assistant", "content": msg.get('content')})

        # Create the message
        response = self.client.messages.create(
            model=provider_model,
            max_tokens=kwargs.get('max_tokens', 1000),
            system=system_message,
            messages=conversation_messages,
            temperature=kwargs.get('temperature', 0.7)
        )
        
        # Return in LangChain format
        class MockResponse:
            def __init__(self, content):
                self.content = content
        
        return MockResponse(response.content[0].text)
