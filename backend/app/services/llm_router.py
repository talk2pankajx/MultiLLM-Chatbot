from app.adapters.unified_adapter import unified_adapter
from app.adapters.perplexity_adapter import query_perplexity
from app.adapters.grok_adapter import query_grok
from app.adapters.deepseek_adapter import query_deepseek
from app.adapters.a2i_adapter import query_ai21
from app.adapters.aliyun_adapter import AliyunAdapter
from app.adapters.amazon_adapter import query_amazon
from app.adapters.baidu_adapter import query_baidu
from app.adapters.doubao_adapter import query_doubao
from app.adapters.longcat_adapter import LongcatAdapter
from app.adapters.qwen_adapter import query_qwen
from app.adapters.tencent_adapter import query_tencent
from app.adapters.writer_adapter import query_writer
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import yaml
import os

# Simple model registry
class ModelRegistry:
    def __init__(self):
        self.models = []
        self.model_config = {}
        self.load_models()
    
    def load_models(self):
        config_path = os.path.join(os.path.dirname(__file__), "../../config/model.yaml")
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                models = config.get('models', [])
                self.models = [model['id'] for model in models]
                self.model_config = {model['id']: model for model in models}
        except Exception as e:
            # Fallback to hardcoded models if YAML fails
            self.models = [
                "openai/gpt-4o", "openai/gpt-4o-mini", "anthropic/claude-sonnet-4",
                "perplexity/sonar", "mistral/large", "google/gemini-1.5-pro",
                "cohere/command-r-plus", "deepseek/chat", "ai21/jamba-large"
            ]
            self.model_config = {}
    
    def get_provider_model(self, model_id):
        if model_id in self.model_config:
            return self.model_config[model_id]['provider_model']
        # Fallback: extract from id
        try:
            return model_id.split('/', 1)[1]
        except:
            return model_id
    
    def list(self):
        return self.models

registry = ModelRegistry()

def convert_messages(messages):
    converted = []
    for msg in messages:
        if msg.role == "user":
            converted.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            converted.append(AIMessage(content=msg.content))
        elif msg.role == "system":
            converted.append(SystemMessage(content=msg.content))
        else:
            converted.append(HumanMessage(content=msg.content))  # default
    return converted

def query_model(model: str, messages: list) -> str:
    user_prompt = messages[-1].content if messages else "Hello"
    converted_messages = convert_messages(messages)

    try:
        provider, provider_model = model.split('/', 1)
    except ValueError:
        return f"⚠️ Invalid model format: {model}"

    # Use unified adapter for main providers that support proxy gateway
    if provider.lower() in ["openai", "anthropic", "mistral", "google", "cohere"]:
        return unified_adapter.invoke(converted_messages, provider_model=model).content

    elif provider.lower() == "perplexity":
        return query_perplexity(user_prompt, provider_model)

    elif provider.lower() == "xai":
        return query_grok(user_prompt, provider_model)

    elif provider.lower() == "deepseek":
        return query_deepseek(user_prompt, provider_model)

    elif provider.lower() == "ai21":
        return query_ai21(user_prompt, provider_model)

    elif provider.lower() == "aliyun":
        adapter = AliyunAdapter()
        return adapter.query(user_prompt, provider_model)

    elif provider.lower() == "amazon":
        return query_amazon(user_prompt, provider_model)

    elif provider.lower() == "baidu":
        return query_baidu(user_prompt, provider_model)

    elif provider.lower() == "doubao":
        return query_doubao(user_prompt, provider_model)

    elif provider.lower() == "longcat":
        adapter = LongcatAdapter()
        return adapter.query(user_prompt, provider_model)

    elif provider.lower() == "qwen":
        return query_qwen(user_prompt, provider_model)

    elif provider.lower() == "tencent":
        return query_tencent(user_prompt, provider_model)

    elif provider.lower() == "writer":
        return query_writer(user_prompt, provider_model)

    else:
        return f"⚠️ Provider {provider} not supported"
