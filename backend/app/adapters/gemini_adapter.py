import google.generativeai as genai
from .base import BaseAdapter

class GeminiAdapter(BaseAdapter):
    def __init__(self):
        super().__init__("google")
        # Configure the API key
        genai.configure(api_key=self.api_key)

    def get_llm(self, provider_model: str):
        """Get LLM instance - for compatibility with existing code"""
        return self

    def invoke(self, messages, **kwargs):
        """Invoke the model with messages"""
        # Convert LangChain messages to Gemini format
        system_instruction = None
        conversation_parts = []
        
        for msg in messages:
            if hasattr(msg, 'type'):
                if msg.type == 'system':
                    system_instruction = msg.content
                elif msg.type == 'human':
                    conversation_parts.append({"role": "user", "parts": [msg.content]})
                elif msg.type == 'ai':
                    conversation_parts.append({"role": "model", "parts": [msg.content]})
            else:
                # Fallback for dict-like messages
                if msg.get('role') == 'system':
                    system_instruction = msg.get('content')
                elif msg.get('role') == 'user':
                    conversation_parts.append({"role": "user", "parts": [msg.get('content')]})
                elif msg.get('role') == 'assistant':
                    conversation_parts.append({"role": "model", "parts": [msg.get('content')]})

        # Get the model
        model = genai.GenerativeModel(
            model_name=provider_model,
            system_instruction=system_instruction
        )
        
        # Generate content
        response = model.generate_content(
            conversation_parts[-1]["parts"][0] if conversation_parts else "Hello",
            generation_config=genai.types.GenerationConfig(
                temperature=kwargs.get('temperature', 0.7),
                max_output_tokens=kwargs.get('max_tokens', 1000)
            )
        )
        
        # Return in LangChain format
        class MockResponse:
            def __init__(self, content):
                self.content = content
        
        return MockResponse(response.text)
