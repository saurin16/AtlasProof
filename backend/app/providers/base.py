from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    name = "base"

    @abstractmethod
    async def complete(self, system: str, prompt: str) -> str: ...

    @abstractmethod
    async def structured_complete(self, system: str, prompt: str, schema: type[T]) -> T: ...

