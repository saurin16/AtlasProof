import json

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import Settings
from app.providers.base import LLMProvider, T


class NvidiaProvider(LLMProvider):
    name = "nvidia"

    def __init__(self, settings: Settings):
        if not settings.nvidia_api_key:
            raise ValueError("NVIDIA_API_KEY is required for live analysis")
        self.settings = settings

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=4), reraise=True)
    async def complete(self, system: str, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{self.settings.nvidia_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.nvidia_api_key}"},
                json={"model": self.settings.nvidia_model, "temperature": 0.1,
                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]},
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

    async def structured_complete(self, system: str, prompt: str, schema: type[T]) -> T:
        raw = await self.complete(system + " Return only valid JSON.", prompt + f"\nSchema: {json.dumps(schema.model_json_schema())}")
        clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
        return schema.model_validate_json(clean)


class UnavailableProvider(LLMProvider):
    name = "unavailable"
    async def complete(self, system: str, prompt: str) -> str:
        raise RuntimeError("Live AI provider unavailable. Add NVIDIA_API_KEY or use Demo Case.")
    async def structured_complete(self, system: str, prompt: str, schema: type[T]) -> T:
        raise RuntimeError("Live AI provider unavailable. Add NVIDIA_API_KEY or use Demo Case.")

