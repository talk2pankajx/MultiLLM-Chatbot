from openai import OpenAI
from app.core.config import settings

def get_openai_llm(provider_model: str):
    client = OpenAI(
        api_key=settings.UNIFIED_API_KEY,
        base_url=settings.OPENAI_BASE_URL
    )
    
    class OpenAILangChainWrapper:
        def __init__(self, client, model):
            self.client = client
            self.model = model
        
        def invoke(self, messages, **kwargs):
            # Convert LangChain messages to OpenAI format
            openai_messages = []
            
            for msg in messages:
                if hasattr(msg, 'type'):
                    if msg.type == 'system':
                        openai_messages.append({"role": "system", "content": msg.content})
                    elif msg.type == 'human':
                        openai_messages.append({"role": "user", "content": msg.content})
                    elif msg.type == 'ai':
                        openai_messages.append({"role": "assistant", "content": msg.content})
                else:
                    # Fallback for dict-like messages
                    openai_messages.append({
                        "role": msg.get('role', 'user'),
                        "content": msg.get('content', str(msg))
                    })
            
            # Create the completion
            response = self.client.chat.completions.create(
                model=self.model,
                messages=openai_messages,
                temperature=kwargs.get('temperature', 0.7),
                max_tokens=kwargs.get('max_tokens', 1000)
            )
            
            # Return in LangChain format
            class MockResponse:
                def __init__(self, content):
                    self.content = content
            
            return MockResponse(response.choices[0].message.content)
    
    return OpenAILangChainWrapper(client, provider_model)
