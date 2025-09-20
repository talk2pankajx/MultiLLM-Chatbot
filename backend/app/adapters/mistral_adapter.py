from mistralai import Mistral
from app.core.config import settings

def get_mistral_llm(provider_model: str):
    client = Mistral(api_key=settings.UNIFIED_API_KEY)
    
    class MistralLangChainWrapper:
        def __init__(self, client, model):
            self.client = client
            self.model = model
        
        def invoke(self, messages, **kwargs):
            # Convert LangChain messages to Mistral format
            mistral_messages = []
            
            for msg in messages:
                if hasattr(msg, 'type'):
                    if msg.type == 'system':
                        mistral_messages.append({"role": "system", "content": msg.content})
                    elif msg.type == 'human':
                        mistral_messages.append({"role": "user", "content": msg.content})
                    elif msg.type == 'ai':
                        mistral_messages.append({"role": "assistant", "content": msg.content})
                else:
                    # Fallback for dict-like messages
                    mistral_messages.append({
                        "role": msg.get('role', 'user'),
                        "content": msg.get('content', str(msg))
                    })
            
            # Create the chat completion
            response = self.client.chat.complete(
                model=self.model,
                messages=mistral_messages,
                temperature=kwargs.get('temperature', 0.7),
                max_tokens=kwargs.get('max_tokens', 1000)
            )
            
            # Return in LangChain format
            class MockResponse:
                def __init__(self, content):
                    self.content = content
            
            return MockResponse(response.choices[0].message.content)
    
    return MistralLangChainWrapper(client, provider_model)
