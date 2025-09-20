# app/core/modelspec.py
from dataclasses import dataclass
from typing import List, Dict, Any
import yaml, os

@dataclass(frozen=True)
class ModelSpec:
    id: str                 # e.g., "anthropic/claude-sonnet-4"
    provider: str           # "anthropic"
    provider_model: str     # "claude-sonnet-4-20250514"
    caps: List[str]         # ["text","vision","tools","streaming",...]
    status: str = "stable"
    extra: Dict[str, Any] = None

class ModelRegistry:
    def __init__(self, path="config/models.yaml"):
        with open(path, "r") as f:
            raw = yaml.safe_load(f)
        self.base_url = os.getenv("GATEWAY_BASE_URL", raw["defaults"]["base_url"])
        self.api_key  = os.getenv("UNIFIED_API_KEY", raw["defaults"]["api_key"])
        self._models = {m["id"]: ModelSpec(**m) for m in raw["models"]}

    def get(self, model_id: str) -> ModelSpec:
        return self._models[model_id]

    def by_provider(self, provider: str) -> List[ModelSpec]:
        return [m for m in self._models.values() if m.provider == provider]

    def choose(self, need_caps: List[str], provider: str | None = None) -> ModelSpec:
        cset = set(need_caps)
        pool = self._models.values() if not provider else self.by_provider(provider)
        # simple heuristic: prefer stable, most caps
        ranked = sorted(
            (m for m in pool if cset.issubset(set(m.caps))),
            key=lambda m: (m.status != "stable", -len(m.caps))
        )
        if not ranked:
            raise ValueError(f"No model satisfies caps={need_caps} provider={provider}")
        return ranked[0]
