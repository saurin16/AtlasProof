from app.providers.base import LLMProvider, T


class DeterministicDemoProvider(LLMProvider):
    """Marker provider: demo reasoning is deterministic and fixture-driven."""
    name = "deterministic-demo"
    async def complete(self, system: str, prompt: str) -> str:
        return "Deterministic demo provider"
    async def structured_complete(self, system: str, prompt: str, schema: type[T]) -> T:
        raise NotImplementedError("Typed demo outputs are created by dedicated fixture agents")

