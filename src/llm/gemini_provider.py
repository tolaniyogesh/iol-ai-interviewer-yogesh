from google import genai
from google.genai import types
from typing import List, AsyncIterator
from .base import BaseLLMProvider, Message

class GeminiProvider(BaseLLMProvider):
    def __init__(self, api_key: str, model_name: str = None, temperature: float = 0.7, max_tokens: int = 2000):
        super().__init__(api_key, model_name, temperature, max_tokens)
        self.client = genai.Client(api_key=self.api_key)

    def get_default_model(self) -> str:
        return "gemini-2.0-flash-exp"

    async def generate(self, messages: List[Message], **kwargs) -> str:
        prompt = self._format_messages_for_gemini(messages)
        
        response = await self.client.aio.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=self.temperature,
                max_output_tokens=self.max_tokens,
            )
        )
        
        return response.text

    async def generate_stream(self, messages: List[Message], **kwargs) -> AsyncIterator[str]:
        prompt = self._format_messages_for_gemini(messages)
        
        async for chunk in self.client.aio.models.generate_content_stream(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=self.temperature,
                max_output_tokens=self.max_tokens,
            )
        ):
            if chunk.text:
                yield chunk.text

    def _format_messages_for_gemini(self, messages: List[Message]) -> str:
        formatted = []
        for msg in messages:
            if msg.role == "system":
                formatted.append(f"System: {msg.content}")
            elif msg.role == "user":
                formatted.append(f"User: {msg.content}")
            elif msg.role == "assistant":
                formatted.append(f"Assistant: {msg.content}")
        return "\n\n".join(formatted)
