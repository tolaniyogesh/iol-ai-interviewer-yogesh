from typing import Any, Optional
from loguru import logger
from .base import BaseLLMProvider
from .gemini_provider import GeminiProvider

class LLMFactory:
    """Factory for creating Gemini LLM provider instance"""
    
    @staticmethod
    def create_provider(
        config: Optional[Any] = None,
        provider_type: str = "gemini",
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> BaseLLMProvider:
        """
        Create a Gemini LLM provider instance
        
        Args:
            config: LLM configuration object with gemini_api_key (optional)
            provider_type: Type of provider (currently only 'gemini')
            api_key: Direct API key (overrides config)
            model_name: Model name (overrides config)
            temperature: Temperature setting
            max_tokens: Max tokens setting
            
        Returns:
            GeminiProvider instance
            
        Raises:
            ValueError: If Gemini API key is not provided
        """
        logger.info("Creating Gemini LLM provider")
        
        # Use direct parameters if provided, otherwise use config
        if api_key:
            final_api_key = api_key
            final_model = model_name or "gemini-2.0-flash-exp"
            final_temp = temperature
            final_tokens = max_tokens
        elif config:
            final_api_key = config.gemini_api_key
            final_model = config.model_name or "gemini-pro"
            final_temp = config.temperature
            final_tokens = config.max_tokens
        else:
            raise ValueError("Either config or api_key must be provided")
        
        if not final_api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY in .env file")
        
        return GeminiProvider(
            api_key=final_api_key,
            model_name=final_model,
            temperature=final_temp,
            max_tokens=final_tokens
        )
