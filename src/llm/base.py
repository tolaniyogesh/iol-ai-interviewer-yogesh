from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, AsyncIterator

class Message:
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content

    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}

class BaseLLMProvider(ABC):
    def __init__(self, api_key: str, model_name: Optional[str] = None, temperature: float = 0.7, max_tokens: int = 2000):
        self.api_key = api_key
        self.model_name = model_name or self.get_default_model()
        self.temperature = temperature
        self.max_tokens = max_tokens

    @abstractmethod
    def get_default_model(self) -> str:
        pass

    @abstractmethod
    async def generate(self, messages: List[Message], **kwargs) -> str:
        pass

    @abstractmethod
    async def generate_stream(self, messages: List[Message], **kwargs) -> AsyncIterator[str]:
        pass

    def format_messages(self, messages: List[Message]) -> Any:
        return [msg.to_dict() for msg in messages]
