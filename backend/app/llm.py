# app/llm.py
from app.core.model_spec import ModelRegistry
from app.providers.base import GatewayClient

registry = ModelRegistry()
gw = GatewayClient(registry.base_url, registry.api_key)

def llm_call(model_id: str, messages, **kwargs):
    spec = registry.get(model_id)
    payload = {"model": spec.provider_model, "messages": messages, **kwargs}
    return gw.chat(spec.provider, spec.provider_model, payload)
